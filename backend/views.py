from datetime import datetime, date
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from sqlalchemy import or_
from models import db, Vehicle, Booking, Review

views_bp = Blueprint("views", __name__)

TYPE_LABELS = {"car": "Легковые авто", "moto": "Мотоциклы", "truck": "Грузовые"}
TYPE_LABEL_SINGULAR = {"car": "Автомобиль", "moto": "Мотоцикл", "truck": "Грузовик"}


@views_bp.app_context_processor
def inject_globals():
    return {"TYPE_LABELS": TYPE_LABELS, "TYPE_LABEL_SINGULAR": TYPE_LABEL_SINGULAR, "CITY": "Ош"}


@views_bp.route("/")
def index():
    featured = Vehicle.query.order_by(Vehicle.id.desc()).limit(8).all()
    cars = Vehicle.query.filter_by(type="car").count()
    motos = Vehicle.query.filter_by(type="moto").count()
    trucks = Vehicle.query.filter_by(type="truck").count()
    return render_template("index.html", featured=featured, stats={"car": cars, "moto": motos, "truck": trucks})


@views_bp.route("/catalog/<vtype>")
def catalog(vtype):
    if vtype not in TYPE_LABELS:
        abort(404)
    q = request.args.get("q", "").strip()
    brand = request.args.get("brand", "").strip()
    sort = request.args.get("sort", "new")

    query = Vehicle.query.filter_by(type=vtype)
    if q:
        query = query.filter(or_(Vehicle.title.ilike(f"%{q}%"), Vehicle.brand.ilike(f"%{q}%")))
    if brand:
        query = query.filter(Vehicle.brand == brand)
    if sort == "price_asc":
        query = query.order_by(Vehicle.price_per_day.asc())
    elif sort == "price_desc":
        query = query.order_by(Vehicle.price_per_day.desc())
    else:
        query = query.order_by(Vehicle.id.desc())

    items = query.all()
    brands = sorted({v.brand for v in Vehicle.query.filter_by(type=vtype).all()})
    return render_template("catalog.html", items=items, vtype=vtype, brands=brands, q=q, brand=brand, sort=sort)


@views_bp.route("/vehicle/<int:vid>")
def vehicle(vid):
    v = Vehicle.query.get_or_404(vid)
    return render_template("vehicle.html", v=v)


@views_bp.route("/vehicle/<int:vid>/review", methods=["POST"])
@login_required
def add_review(vid):
    v = Vehicle.query.get_or_404(vid)
    try:
        rating = int(request.form.get("rating", 5))
    except ValueError:
        rating = 5
    rating = max(1, min(5, rating))
    text = request.form.get("text", "").strip()
    if not text:
        flash("Напишите текст отзыва", "warning")
        return redirect(url_for("views.vehicle", vid=v.id))
    db.session.add(Review(vehicle_id=v.id, user_id=current_user.id, rating=rating, text=text))
    db.session.commit()
    flash("Отзыв добавлен", "success")
    return redirect(url_for("views.vehicle", vid=v.id))


@views_bp.route("/book/<int:vid>", methods=["GET", "POST"])
@login_required
def book(vid):
    v = Vehicle.query.get_or_404(vid)
    if request.method == "POST":
        try:
            start = datetime.strptime(request.form["start_date"], "%Y-%m-%d").date()
            end = datetime.strptime(request.form["end_date"], "%Y-%m-%d").date()
        except (KeyError, ValueError):
            flash("Укажите корректные даты", "danger")
            return redirect(url_for("views.book", vid=vid))
        if start < date.today():
            flash("Дата начала не может быть в прошлом", "danger")
            return redirect(url_for("views.book", vid=vid))
        if end < start:
            flash("Дата окончания раньше даты начала", "danger")
            return redirect(url_for("views.book", vid=vid))
        days = (end - start).days + 1
        total = days * v.price_per_day
        b = Booking(vehicle_id=v.id, user_id=current_user.id, start_date=start, end_date=end, total_price=total)
        db.session.add(b)
        db.session.commit()
        flash(f"Бронь оформлена! К оплате: {total} сом ({days} дн.)", "success")
        return redirect(url_for("views.my_bookings"))
    return render_template("book.html", v=v)


@views_bp.route("/my-bookings")
@login_required
def my_bookings():
    bookings = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.created_at.desc()).all()
    return render_template("my_bookings.html", bookings=bookings)


@views_bp.route("/booking/<int:bid>/cancel", methods=["POST"])
@login_required
def cancel_booking(bid):
    b = Booking.query.get_or_404(bid)
    if b.user_id != current_user.id and not current_user.is_admin:
        abort(403)
    b.status = "cancelled"
    db.session.commit()
    flash("Бронь отменена", "info")
    return redirect(url_for("views.my_bookings"))


@views_bp.route("/my-vehicles")
@login_required
def my_vehicles():
    items = Vehicle.query.filter_by(owner_id=current_user.id).all()
    return render_template("my_vehicles.html", items=items)


@views_bp.route("/add-vehicle", methods=["GET", "POST"])
@login_required
def add_vehicle():
    if request.method == "POST":
        try:
            v = Vehicle(
                type=request.form["type"],
                brand=request.form["brand"].strip(),
                title=request.form["title"].strip(),
                year=int(request.form.get("year") or 0) or None,
                price_per_day=int(request.form["price_per_day"]),
                image_url=request.form.get("image_url", "").strip(),
                description=request.form.get("description", "").strip(),
                owner_id=current_user.id,
            )
        except (KeyError, ValueError):
            flash("Заполните обязательные поля корректно", "danger")
            return redirect(url_for("views.add_vehicle"))
        db.session.add(v)
        db.session.commit()
        flash("Транспорт добавлен", "success")
        return redirect(url_for("views.my_vehicles"))
    return render_template("add_vehicle.html")


@views_bp.route("/vehicle/<int:vid>/delete", methods=["POST"])
@login_required
def delete_vehicle(vid):
    v = Vehicle.query.get_or_404(vid)
    if v.owner_id != current_user.id and not current_user.is_admin:
        abort(403)
    db.session.delete(v)
    db.session.commit()
    flash("Транспорт удалён", "info")
    return redirect(url_for("views.my_vehicles"))


@views_bp.route("/about")
def about():
    return render_template("about.html")


@views_bp.route("/rules")
def rules():
    return render_template("rules.html")
