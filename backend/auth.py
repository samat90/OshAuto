from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from models import db, User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        password2 = request.form.get("password2", "")

        if not name or not email or not password:
            flash("Заполните все обязательные поля", "danger")
            return render_template("register.html")
        if password != password2:
            flash("Пароли не совпадают", "danger")
            return render_template("register.html")
        if User.query.filter_by(email=email).first():
            flash("Пользователь с таким email уже существует", "danger")
            return render_template("register.html")

        user = User(name=name, email=email, phone=phone)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash("Регистрация прошла успешно!", "success")
        return redirect(url_for("views.index"))
    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        login_value = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        # admin может логиниться по логину "admin" или email
        user = User.query.filter((User.email == login_value) | (User.name == login_value)).first()
        if user and user.check_password(password):
            login_user(user)
            flash(f"Добро пожаловать, {user.name}!", "success")
            return redirect(url_for("admin.dashboard") if user.is_admin else url_for("views.index"))
        flash("Неверный логин или пароль", "danger")
    return render_template("login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Вы вышли из аккаунта", "info")
    return redirect(url_for("views.index"))
