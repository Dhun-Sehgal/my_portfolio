import os

from flask import Flask, g, request
from sqlalchemy import select
from werkzeug.exceptions import HTTPException
from werkzeug.middleware.proxy_fix import ProxyFix

from . import config, db, security
from .models import Owner


def create_app(overrides=None):
    app = Flask(__name__, static_folder=None)
    app.config.update(config.load())
    app.config.update(overrides or {})
    if (n := app.config["TRUSTED_PROXIES"]):
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=n, x_proto=n, x_host=n)

    engine, make_session = db.connect(app.config["DATABASE_URL"])
    app.extensions["db"] = (engine, make_session)
    db.init(engine, make_session)
    email, password = os.getenv("OWNER_EMAIL"), os.getenv("OWNER_PASSWORD")
    if email and password:
        with make_session() as s:
            if not s.scalars(select(Owner)).first():
                db.set_owner(s, email, password)

    app.before_request(security.same_origin_only)

    @app.before_request
    def open_db():
        g.db = make_session()

    @app.teardown_request
    def close_db(_):
        if (s := g.pop("db", None)):
            s.close()

    app.after_request(security.headers)

    @app.errorhandler(HTTPException)
    def http_error(e):
        if request.path.startswith("/api/"):
            text = {404: "Not found.", 405: "Not allowed.", 413: "Use an image smaller than 8 MB."}.get(e.code, e.name)
            return security.fail(e.code, text)
        return e

    @app.errorhandler(Exception)
    def crash(e):
        app.logger.exception("Unhandled error")
        return security.fail(500, "Something went wrong on the server. Try again.")

    from .routes import admin, auth, public
    for module in (admin, auth, public):
        app.register_blueprint(module.bp)
    return app
