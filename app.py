from flask import Flask, redirect, url_for, session
from config import Config
from backend.auth import auth_bp
from backend.routes import main_bp
from utils.helpers import init_db

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    with app.app_context():
        init_db()

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)

    @app.route("/")
    def home():
        if session.get("user_id"):
            return redirect(url_for("main.dashboard"))
        return redirect(url_for("main.index"))

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
