"""Заполняет БД демо-данными.

Использование:
  python seed.py            # пересоздать БД с демо-данными
  populate()                # вызывается из app.create_app() при пустой БД
"""
from datetime import date, timedelta
import random
from models import db, User, Vehicle, Booking, Review


def populate(reset=False):
    """Заполняет БД демо-данными. Должна вызываться внутри app_context."""
    if reset:
        db.drop_all()
        db.create_all()

    # --- Админ ---
    admin = User(name="admin", email="admin@oshauto.kg", phone="+996 555 000 000", is_admin=True)
    admin.set_password("admin")
    db.session.add(admin)

    # --- Пользователи ---
    users_data = [
        ("Азамат Турдубеков", "azamat@mail.kg", "+996 555 111 222", "qwerty123"),
        ("Айгуль Орозова",   "aigul@mail.kg",  "+996 700 333 444", "qwerty123"),
        ("Бакыт Жунусов",    "bakyt@mail.kg",  "+996 707 555 666", "qwerty123"),
        ("Нурлан Сатыбалдиев","nurlan@mail.kg","+996 555 777 888", "qwerty123"),
        ("Жылдыз Асанова",   "jyldyz@mail.kg", "+996 700 999 000", "qwerty123"),
    ]
    users = []
    for name, email, phone, pwd in users_data:
        u = User(name=name, email=email, phone=phone)
        u.set_password(pwd)
        db.session.add(u)
        users.append(u)
    db.session.flush()

    def img(tag, seed):
        return f"https://loremflickr.com/600/400/{tag}?lock={seed}"

    vehicles_data = [
        ("car", "Toyota",   "Toyota Camry XV70 седан",        2021, 4500, img("sedan,car", 11)),
        ("car", "Toyota",   "Toyota Land Cruiser Prado 150",  2020, 7500, img("suv,car", 12)),
        ("car", "Honda",    "Honda Fit III рестайлинг",        2019, 2500, img("hatchback,car", 13)),
        ("car", "Mercedes", "Mercedes-Benz E-Class W213",      2022, 9000, img("mercedes,car", 14)),
        ("car", "BMW",      "BMW 5 Series G30",                2021, 8500, img("bmw,car", 15)),
        ("car", "Hyundai",  "Hyundai Sonata DN8",              2022, 3800, img("hyundai,car", 16)),
        ("car", "Lexus",    "Lexus RX 350 IV",                 2020, 8000, img("lexus,suv", 17)),
        ("car", "Honda",    "Honda CR-V V поколение",          2020, 4200, img("honda,suv", 18)),

        ("moto", "Yamaha",   "Yamaha MT-07",                   2022, 2800, img("motorcycle,yamaha", 21)),
        ("moto", "Honda",    "Honda CB650R Neo Sports Cafe",   2021, 3200, img("motorcycle,honda", 22)),
        ("moto", "Kawasaki", "Kawasaki Ninja 400",             2020, 2500, img("motorcycle,sport", 23)),
        ("moto", "BMW",      "BMW R 1250 GS",                  2022, 4500, img("motorcycle,touring", 24)),
        ("moto", "Suzuki",   "Suzuki GSX-S750",                2019, 2200, img("motorcycle,street", 25)),

        ("truck", "Mercedes", "Mercedes-Benz Sprinter 316 CDI", 2019, 5500, img("van,delivery", 31)),
        ("truck", "Hyundai",  "Hyundai Porter II",              2018, 3500, img("truck,small", 32)),
        ("truck", "Isuzu",    "Isuzu NQR 75 фургон",            2020, 6000, img("truck,cargo", 33)),
        ("truck", "Kamaz",    "КАМАЗ 65117 бортовой",           2017, 7500, img("truck,heavy", 34)),
        ("truck", "Gazel",    "ГАЗель Next цельнометаллическая", 2021, 3200, img("van,cargo", 35)),
    ]

    descriptions = [
        "Чистый салон, обслужено по регламенту, кондиционер работает отлично.",
        "Идеальное состояние, один владелец, полный пакет документов.",
        "Экономичный расход топлива, удобен в городском режиме.",
        "Свежее ТО, новая резина, готов к дальним поездкам.",
        "Просторный салон, мощный двигатель, комфортная подвеска.",
    ]

    rng = random.Random(42)  # детерминированный сидинг для воспроизводимости
    vehicles = []
    for vtype, brand, title, year, price, image_url in vehicles_data:
        v = Vehicle(
            type=vtype, brand=brand, title=title, year=year,
            price_per_day=price, image_url=image_url,
            description=rng.choice(descriptions),
            city="Ош", owner_id=rng.choice(users).id,
        )
        db.session.add(v)
        vehicles.append(v)
    db.session.flush()

    review_texts = [
        ("Отличный транспорт, владелец на связи 24/7. Рекомендую!", 5),
        ("Хорошее состояние, но был небольшой дефект, который быстро устранили.", 4),
        ("Всё прошло гладко, спасибо за аренду!", 5),
        ("Цена соответствует качеству. Возьму ещё.", 4),
        ("В целом нормально, ожидал чуть лучше.", 3),
        ("Машина чистая, заправлена, документы в порядке.", 5),
        ("Удобный процесс бронирования, никаких задержек.", 5),
        ("Подойдёт для коротких поездок по городу.", 4),
    ]
    for v in vehicles:
        for _ in range(rng.randint(0, 3)):
            text, rating = rng.choice(review_texts)
            db.session.add(Review(vehicle_id=v.id, user_id=rng.choice(users).id, rating=rating, text=text))

    today = date.today()
    for _ in range(12):
        v = rng.choice(vehicles)
        user = rng.choice(users)
        offset_start = rng.randint(-30, 10)
        duration = rng.randint(1, 7)
        start = today + timedelta(days=offset_start)
        end = start + timedelta(days=duration)
        status = "completed" if end < today else "active"
        db.session.add(Booking(
            vehicle_id=v.id, user_id=user.id,
            start_date=start, end_date=end,
            total_price=(duration + 1) * v.price_per_day,
            status=status,
        ))

    db.session.commit()


if __name__ == "__main__":
    from app import create_app
    a = create_app()
    with a.app_context():
        # пересоздаём с нуля при ручном запуске
        db.drop_all()
        db.create_all()
        populate()
        print("[OK] Database seeded")
        print("  Admin login: admin / admin")
        print(f"  Users: {User.query.count()}, Vehicles: {Vehicle.query.count()}, Bookings: {Booking.query.count()}")
