import os

from flask import Flask

from .routes import bp
from .services import BankService


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-secret")
    if test_config:
        app.config.update(test_config)
    # Simulated in-memory banking data (no real data is ever used)
    app.extensions["bank"] = BankService()
    app.register_blueprint(bp)
    return app
