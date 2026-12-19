# VideoHost — Flask + SQLite

## Запуск
Требуется Python 3.10+.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

Установите секретный ключ `SECRET_KEY` в окружении перед запуском. Затем:

```bash
flask --app app init-db
flask --app app create-admin
flask --app app run --debug
```

Откройте http://127.0.0.1:5000. Команда `create-admin` интерактивно запросит логин, email и пароль. Публичная регистрация всегда создаёт роль `user`.

## Возможности
Регистрация/вход/выход; роли гость, пользователь, администратор; загрузка MP4/WebM/MOV до 500 МБ; HTML5-просмотр; лайки и дизлайки с изменением/отменой; комментарии и их удаление автором или администратором; профиль; административный список, поиск, блокировка, разблокировка и удаление видео.

## Важно для production
Не используйте Flask debug-сервер в production. Настройте HTTPS, WSGI-сервер (например Gunicorn), reverse proxy, надёжный `SECRET_KEY`, резервное копирование, лимиты и проверку фактического содержимого загружаемых файлов. Проверка расширения здесь является базовой, а не гарантией безопасности файла. Видео хранятся в `uploads/`, SQLite — в `instance/videohost.db`.
