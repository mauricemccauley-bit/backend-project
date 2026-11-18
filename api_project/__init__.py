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


    return app