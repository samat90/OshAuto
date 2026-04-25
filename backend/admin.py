from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, request, flash, abort
from flask_login import login_required, current_user
from models import db, User, Vehicle, Booking, Review

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(f):
    @wraps(f)
    @login_required
    def wrapper(*args, **kwargs):
        if not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return wrapper


@admin_bp.route("/")
@admin_required
def dashboard():
    stats = {
        "users": User.query.count(),
        "vehicles": Vehicle.query.count(),
        "bookings": Booking.query.count(),
        "reviews": Review.query.count(),
        "active_bookings": Booking.query.filter_by(status="active").count(),
        "revenue": sum(b.total_price for b in Booking.query.filter(Booking.status != "cancelled").all()),
    }
    recent_bookings = Booking.query.order_by(Booking.created_at.desc()).limit(8).all()
    return render_template("admin/dashboard.html", stats=stats, recent_bookings=recent_bookings)


@admin_bp.route("/users")
@admin_required
def users():
    return render_template("admin/users.html", users=User.query.order_by(User.id.desc()).all())


@admin_bp.route("/users/<int:uid>/delete", methods=["POST"])
@admin_required
def delete_user(uid):
    u = User.query.get_or_404(uid)
    if u.id == current_user.id:
        flash("Нельзя удалить самого себя", "danger")
        return redirect(url_for("admin.users"))
    db.session.delete(u)
    db.session.commit()
    flash("Пользователь удалён", "info")
    return redirect(url_for("admin.users"))


@admin_bp.route("/vehicles")
@admin_required
def vehicles():
    return render_template("admin/vehicles.html", items=Vehicle.query.order_by(Vehicle.id.desc()).all())


@admin_bp.route("/vehicles/<int:vid>/delete", methods=["POST"])
@admin_required
def delete_vehicle(vid):
    v = Vehicle.query.get_or_404(vid)
    db.session.delete(v)
    db.session.commit()
    flash("Транспорт удалён", "info")
    return redirect(url_for("admin.vehicles"))


@admin_bp.route("/bookings")
@admin_required
def bookings():
    return render_template("admin/bookings.html", bookings=Booking.query.order_by(Booking.created_at.desc()).all())


@admin_bp.route("/bookings/<int:bid>/status", methods=["POST"])
@admin_required
def update_booking(bid):
    b = Booking.query.get_or_404(bid)
    new_status = request.form.get("status")
    if new_status in ("active", "cancelled", "completed"):
        b.status = new_status
        db.session.commit()
        flash("Статус брони обновлён", "success")
    return redirect(url_for("admin.bookings"))
