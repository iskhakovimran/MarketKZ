from flask import Flask, request, jsonify, session, render_template
import sqlite3, secrets
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash
app=Flask(__name__)
app.secret_key=secrets.token_hex(32)
DB=Path(__file__).with_name('market.db')
def db():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); return c
with db() as c:
 c.executescript('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL,password_hash TEXT NOT NULL,role TEXT DEFAULT 'user'); CREATE TABLE IF NOT EXISTS categories(id INTEGER PRIMARY KEY,name TEXT UNIQUE); CREATE TABLE IF NOT EXISTS ads(id INTEGER PRIMARY KEY,title TEXT NOT NULL,description TEXT NOT NULL,price INTEGER NOT NULL CHECK(price>=0),category_id INTEGER REFERENCES categories(id),user_id INTEGER REFERENCES users(id));''')
 c.execute('INSERT OR IGNORE INTO users VALUES(1,?,?,?)',('admin',generate_password_hash('Demo12345'),'admin'))
 for i,n in enumerate(['Электроника','Транспорт','Дом и сад','Одежда','Услуги'],1): c.execute('INSERT OR IGNORE INTO categories VALUES(?,?)',(i,n))
 if not c.execute('SELECT 1 FROM ads').fetchone():
  c.executemany('INSERT INTO ads(title,description,price,category_id,user_id) VALUES(?,?,?,?,1)', [('Ноутбук Acer','Хорошее состояние, зарядка в комплекте',180000,1),('Велосипед','Городской велосипед',65000,2),('Рабочий стол','Удобный стол для учебы',35000,3),('Куртка','Зимняя куртка',25000,4)])
def err(s,n): return jsonify(error=s),n
@app.route('/')
@app.route('/login')
@app.route('/register')
@app.route('/new')
@app.route('/admin')
@app.route('/ad/<int:id>')
@app.route('/edit/<int:id>')
def page(id=None): return render_template('index.html')
@app.get('/api/me')
def me(): return jsonify(user=session.get('user'))
@app.post('/api/<action>')
def auth(action):
 if action=='logout': session.clear(); return jsonify(ok=True)
 if action not in ('login','register'): return err('Не найдено',404)
 d=request.get_json(silent=True) or {}; u=d.get('username',''); p=d.get('password','')
 if not isinstance(u,str) or not isinstance(p,str) or len(u.strip())<3 or len(p)<6: return err('Имя от 3, пароль от 6 символов',400)
 u=u.strip()
 with db() as c:
  if action=='register':
   try: c.execute('INSERT INTO users(username,password_hash) VALUES(?,?)',(u,generate_password_hash(p)))
   except sqlite3.IntegrityError: return err('Имя занято',400)
   return jsonify(ok=True),201
  r=c.execute('SELECT * FROM users WHERE username=?',(u,)).fetchone()
  if not r or not check_password_hash(r['password_hash'],p): return err('Неверный логин или пароль',401)
  session['user']={k:r[k] for k in ('id','username','role')}; return jsonify(ok=True)
@app.get('/api/categories')
def cats():
 with db() as c: return jsonify([dict(r) for r in c.execute('SELECT * FROM categories')])
@app.route('/api/ads',methods=['GET','POST'])
@app.route('/api/ads/<int:id>',methods=['GET','PUT','DELETE'])
def ads(id=None):
 with db() as c:
  q='SELECT ads.*,categories.name AS category,users.username FROM ads JOIN categories ON categories.id=ads.category_id JOIN users ON users.id=ads.user_id'
  if request.method=='GET':
   if id is not None:
    r=c.execute(q+' WHERE ads.id=?',(id,)).fetchone(); return jsonify(dict(r)) if r else err('Не найдено',404)
   rows=[dict(r) for r in c.execute(q+' ORDER BY ads.id DESC')]; a=request.args
   try: rows=[r for r in rows if a.get('q','').lower() in r['title'].lower() and (not a.get('category') or r['category_id']==int(a['category'])) and (not a.get('max') or r['price']<=int(a['max']))]
   except ValueError: return err('Неверный фильтр',400)
   return jsonify(rows)
  u=session.get('user')
  if not u: return err('Войдите в аккаунт',401)
  if id is not None:
   r=c.execute('SELECT * FROM ads WHERE id=?',(id,)).fetchone()
   if not r: return err('Не найдено',404)
   if r['user_id']!=u['id'] and u['role']!='admin': return err('Нет доступа',403)
  if request.method=='DELETE': c.execute('DELETE FROM ads WHERE id=?',(id,)); return jsonify(ok=True)
  d=request.get_json(silent=True) or {}
  try:
   t=d['title'].strip(); desc=d['description'].strip(); p=int(d['price']); cat=int(d['category_id']); assert t and desc and p>=0 and c.execute('SELECT 1 FROM categories WHERE id=?',(cat,)).fetchone()
  except (KeyError,ValueError,TypeError,AttributeError,AssertionError): return err('Проверьте поля',400)
  if id is None:
   r=c.execute('INSERT INTO ads(title,description,price,category_id,user_id) VALUES(?,?,?,?,?)',(t,desc,p,cat,u['id'])); return jsonify(id=r.lastrowid),201
  c.execute('UPDATE ads SET title=?,description=?,price=?,category_id=? WHERE id=?',(t,desc,p,cat,id)); return jsonify(id=id)
if __name__=='__main__': app.run(port=5000)
