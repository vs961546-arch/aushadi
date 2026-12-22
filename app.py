import os
import sys
from pathlib import Path

# Keep the one-command entry point working on machines where the default Python
# version does not have compatible scientific-package wheels installed.
if sys.version_info >= (3, 14) and not os.environ.get("AUSHADI_RUNTIME"):
    project_root = Path(__file__).resolve().parent
    compatible_python = project_root / ".venv312" / "Scripts" / "python.exe"
    if compatible_python.exists():
        os.environ["AUSHADI_RUNTIME"] = "1"
        os.execv(str(compatible_python), [str(compatible_python), str(Path(__file__).resolve()), *sys.argv[1:]])

from flask import Flask, render_template
from flask_wtf.csrf import CSRFProtect

from config import Config
from routes.auth import auth_bp
from routes.medicine import medicine_bp
from routes.chatbot import chatbot_bp
from routes.admin import admin_bp


csrf = CSRFProtect()


def create_app(config_object=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if config_object:
        app.config.update(config_object)

    app.config["UPLOAD_FOLDER"] = Path(app.config["UPLOAD_FOLDER"])
    app.config["UPLOAD_FOLDER"].mkdir(parents=True, exist_ok=True)
    csrf.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(medicine_bp)
    app.register_blueprint(chatbot_bp)
    app.register_blueprint(admin_bp)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/health")
    def health():
        return {"status": "ok"}, 200

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(403)
    def forbidden(error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(413)
    def file_too_large(error):
        return render_template("errors/413.html"), 413

    @app.errorhandler(500)
    def server_error(error):
        app.logger.exception("Unhandled server error")
        return render_template("errors/500.html"), 500

    return app


if __name__ == "__main__":
    import os

    application = create_app()

    port = int(os.environ.get("PORT", 10000))

    application.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )
