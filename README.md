# MarketKZ — учебная доска объявлений
Запуск Windows: `py -m pip install flask`, затем `py app.py`. Открыть http://127.0.0.1:5000. Демо-администратор: admin / Demo12345 (только локальная демонстрация).
Frontend: HTML, CSS, JavaScript fetch. Backend: Flask. SQLite: users 1:N ads, categories 1:N ads. База создается автоматически. Пароли хэшируются Werkzeug. Сессии Flask. После перезапуска сервера необходимо войти снова.
API: GET /api/ads (q, category, max), GET /api/ads/{id}, POST /api/ads, PUT /api/ads/{id}, DELETE /api/ads/{id}. JSON объявления: title, description, price, category_id. POST /api/register и /api/login: username,password. POST /api/logout. GET /api/me, GET /api/categories. Ответы 200,201,400,401,403,404. Для изменения нужна сессия владельца или администратора.
Учебный локальный прототип: изображения представлены иконками; не предназначен для публичного размещения без дополнительной защиты. Скриншоты и публикацию GitHub необходимо выполнить самостоятельно после запуска.
