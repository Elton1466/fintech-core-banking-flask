from flask import Flask, jsonify
from config import Config
from . import db


def format_currency(value):
    """Formata um número decimal para o padrão monetário brasileiro (ex: 1200.50 -> 1.200,50)."""
    try:
        if value is None:
            return "0,00"
        us_format = "{:,.2f}".format(value)
        return us_format.replace(",", "X").replace(".", ",").replace("X", ".")
    except (ValueError, TypeError):
        return value


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    app.jinja_env.filters["format_currency"] = format_currency

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "service": "fintech-core-banking-flask"}), 200

    from .routes import home_routes, auth_routes, conta_routes

    app.register_blueprint(home_routes.bp)
    app.register_blueprint(auth_routes.bp)
    app.register_blueprint(conta_routes.bp)

    return app
