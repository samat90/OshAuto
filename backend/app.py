import os
from flask import Flask, render_template
from flask_login import LoginManager
from models import db, User
from auth import auth_bp
from views import views_bp
from admin import admin_bp


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    db_path = os.environ.get("DATABASE_PATH", os.path.join(app.instance_path, "app.db"))
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    login_manager = LoginManager(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Войдите, чтобы продолжить"
    login_manager.login_message_category = "warning"

    @login_manager.user_loader
    def load_user(uid):
        return User.query.get(int(uid))

    app.register_blueprint(auth_bp)
    app.register_blueprint(views_bp)
    app.register_blueprint(admin_bp)

    @app.errorhandler(404)
    def not_found(e):
        return render_template("error.html", code=404, msg="Страница не найдена"), 404

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("error.html", code=403, msg="Доступ запрещён"), 403

    with app.app_context():
        db.create_all()
        # Авто-сидинг, если БД пустая (для первого старта на Render с эфемерным диском)
        if User.query.count() == 0:
            from seed import populate
            populate()

    return app


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    create_app().run(debug=True, host="0.0.0.0", port=port)
