from .config import config_by_name
from .main import main_bp  
from flask import Flask
from .extensions import db, migrate 
from api_project import models  # ensure models are registered 
from api_project.auth import auth_bp

def create_app(config_name='development'):
    app = Flask(__name__)

    app.config.from_object(config_by_name[config_name])

    print("RUNTIME SECRET_KEY:", app.config["SECRET_KEY"])
    print("ACCESS_TOKEN_LIFETIME_MINUTES =", app.config["ACCESS_TOKEN_LIFETIME_MINUTES"])

    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)

    def make_error_response(code, message, status):
        return {
            "code": code,
            "message": message
        }, status

    @app.errorhandler(400)
    def handle_bad_request(error):
        return make_error_response(
            "BAD_REQUEST",
            "The request is invalid.",
            400
        )

    @app.errorhandler(401)
    def handle_unauthorized(error):
        return make_error_response(
            "UNAUTHORIZED",
            "Authentication is required.",
            401
        )

    @app.errorhandler(403)
    def handle_forbidden(error):
        return make_error_response(
            "FORBIDDEN",
            "You do not have permission to access this resource.",
            403
        )

    @app.errorhandler(404)
    def handle_not_found(error):
        return make_error_response(
            "NOT_FOUND",
            "The requested resource was not found.",
            404
        )

    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        return make_error_response(
            "METHOD_NOT_ALLOWED",
            "This method is not allowed for this resource.",
            405
        )

    @app.errorhandler(500)
    def handle_internal_server_error(error):
        return make_error_response(
            "INTERNAL_SERVER_ERROR",
            "An unexpected server error occurred.",
            500
        )

    return app     