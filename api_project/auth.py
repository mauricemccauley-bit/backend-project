from flask import Blueprint, request, current_app
from datetime import datetime, timedelta, timezone
import jwt

from api_project.models import User
from api_project.extensions import db
from werkzeug.security import generate_password_hash, check_password_hash


auth_bp = Blueprint('auth', __name__) 

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Email and password are required."
        }, 400

    user = User.query.filter_by(email=email).first()

    if user is None or not check_password_hash(user.password_hash, password):
        return {
            "code": "INVALID_CREDENTIALS",
            "message": "Invalid email or password."
        }, 401

    
    exp = datetime.now(timezone.utc) + timedelta(
        minutes=current_app.config["ACCESS_TOKEN_LIFETIME_MINUTES"]
    )

    access_token = jwt.encode(
        {
            "user_id": user.id,
            "exp": exp
        },
        current_app.config["SECRET_KEY"],
        algorithm="HS256"
    )

    return {"access_token": access_token}, 200 

@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Email and password are required."
        }, 400

    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        return {
            "code": "USER_EXISTS",
            "message": "An account with this email already exists."
        }, 409

    user = User(
        email=email,
        password_hash=generate_password_hash(password)
    )

    db.session.add(user)
    db.session.commit()

    return {
        "id": user.id,
        "email": user.email
    }, 201