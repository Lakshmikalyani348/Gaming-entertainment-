import os
from pathlib import Path

from flask import Flask, render_template

from config import Config
from extensions import csrf, db, login_manager


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    db_file = Path(app.instance_path) / "database.db"
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL", f"sqlite:///{db_file.as_posix()}"
    )

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to continue."
    login_manager.login_message_category = "info"

    from models.booking import Booking, Payment  # noqa: F401
    from models.package import Package  # noqa: F401
    from models.user import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from routes.admin import admin_bp
    from routes.auth import auth_bp
    from routes.bookings import bookings_bp
    from routes.main import main_bp
    from routes.packages import packages_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(packages_bp)
    app.register_blueprint(bookings_bp)
    app.register_blueprint(admin_bp)

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("error.html", code=403, message="You cannot open this page."), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("error.html", code=404, message="This page does not exist."), 404

    with app.app_context():
        db.create_all()
        from models.seed import seed_data

        seed_data()

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
