# OshAuto — аренда транспорта в Оше (Flask)

Веб-приложение на Flask + SQLite для аренды легковых автомобилей, мотоциклов и грузовиков в городе Ош.

## Запуск

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux/Mac

pip install -r requirements.txt
python seed.py                 # создать БД и загрузить демо-данные
python app.py                  # запустить сервер (http://localhost:5000)
```

## Доступы

- **Админ:** `admin` / `admin`
- **Демо-пользователи:** `azamat@mail.kg`, `aigul@mail.kg` и др. — пароль `qwerty123`

## Возможности

- Каталог транспорта 3 типов (авто/мото/грузовые) с фильтрацией и сортировкой
- Регистрация, вход, личный кабинет
- Добавление собственного транспорта
- Бронирование с расчётом стоимости в сомах
- Отзывы и рейтинг
- Админ-панель: статистика, управление пользователями/транспортом/бронями

## Структура

```
backend/
├── app.py          # фабрика Flask-приложения
├── models.py       # SQLAlchemy модели
├── auth.py         # blueprint авторизации
├── views.py        # blueprint основных страниц
├── admin.py        # blueprint админки
├── seed.py         # сидер демо-данных
├── templates/
└── static/
```
