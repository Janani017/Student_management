from __future__ import annotations

from flask import Flask, render_template
from reactpy.backend.flask import Options, configure

from components.dashboard import DashboardApp
from config import Config
from database import db
from routes.auth_routes import auth_bp
from routes.student_routes import student_bp


def create_app() -> Flask:
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(Config)

    db.init_app(app)

    import database
    database.flask_app = app

    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)

    configure(app, DashboardApp, Options(url_prefix="/_reactpy", cors=False))

    @app.route("/")
    @app.route("/_reactpy/")
    def index():
        return render_template("index.html")

    with app.app_context():
        db.create_all()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True, threaded=True, use_reloader=False)
