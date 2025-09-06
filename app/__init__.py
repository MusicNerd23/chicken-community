import os
from flask import Flask, send_from_directory
from dotenv import load_dotenv
from .extensions import db, migrate, login_manager, csrf, limiter


def create_app() -> Flask:
    """Application factory for Chicken Community (M1 minimal).

    - Loads env vars
    - Registers home blueprint
    - Serves PWA files (manifest, service worker)
    """
    load_dotenv()

    # Point Flask at project-level templates/static
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    app = Flask(
        __name__,
        instance_relative_config=False,
        static_folder=os.path.join(base_dir, "static"),
        template_folder=os.path.join(base_dir, "templates"),
    )

    # Minimal config expanded for M2
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///app.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    # Upload settings (local dev). In production, swap to S3 in services/storage.py
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    app.config["UPLOAD_FOLDER"] = os.path.join(base_dir, "static", "uploads")
    app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024  # 8MB request limit

    # Init extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    csrf.init_app(app)
    limiter.init_app(app)

    # Models import for migrations
    from . import models  # noqa: F401

    # Blueprints
    from .routes.home import bp as home_bp
    app.register_blueprint(home_bp)
    from .routes.auth import bp as auth_bp
    app.register_blueprint(auth_bp)
    from .routes.profile import bp as profile_bp
    app.register_blueprint(profile_bp)
    from .routes.channel import bp as channel_bp
    app.register_blueprint(channel_bp)
    from .routes.report import bp as report_bp
    app.register_blueprint(report_bp)
    from .routes.admin import bp as admin_bp
    app.register_blueprint(admin_bp)
    from .routes.blog import bp as blog_bp
    app.register_blueprint(blog_bp)
    from .routes.marketplace import bp as marketplace_bp
    app.register_blueprint(marketplace_bp)
    from .routes.seo import bp as seo_bp
    app.register_blueprint(seo_bp)
    from .routes.vote import bp as vote_bp
    app.register_blueprint(vote_bp)
    from .routes.reaction import bp as reaction_bp
    app.register_blueprint(reaction_bp)

    # PWA endpoints: serve from app/pwa
    @app.route("/app/pwa/manifest.json")
    def manifest():
        return send_from_directory(os.path.join(app.root_path, "pwa"), "manifest.json")

    @app.route("/app/pwa/service-worker.js")
    def service_worker():
        resp = send_from_directory(os.path.join(app.root_path, "pwa"), "service-worker.js")
        resp.headers["Content-Type"] = "application/javascript"
        return resp

    return app
