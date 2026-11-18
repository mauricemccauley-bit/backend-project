
from flask import Blueprint, request, current_app, g
from datetime import datetime, timedelta, timezone
from functools import wraps
import jwt

from api_project.models import User
from api_project.extensions import db
from werkzeug.security import generate_password_hash, check_password_hash


main_bp = Blueprint('main', __name__)


# JWT authentication decorator
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return {
                "code": "TOKEN_REQUIRED",
                "message": "Authorization token is required."
            }, 401

        parts = auth_header.split()

        if len(parts) != 2 or parts[0] != "Bearer":
            return {
                "code": "INVALID_TOKEN",
                "message": "Invalid authorization header."
            }, 401

        token = parts[1]

        try:
            payload = jwt.decode(
                token,
                current_app.config["SECRET_KEY"],
                algorithms=["HS256"]
            )

            g.user_id = int(payload["sub"])

        except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
            return {
                "code": "INVALID_TOKEN",
                "message": "Invalid or expired token."
            }, 401

        return f(*args, **kwargs)

    return decorated


# Health check route
@main_bp.route('/health', methods=['GET'])
def health_check():
    return {"status": "healthy"}, 200


# User registration route
@main_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    if data is None:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Email and password are required."
        }, 400

    email = data.get('email')
    password = data.get('password')

    if (
        not isinstance(email, str)
        or not email.strip()
        or not isinstance(password, str)
        or not password.strip()
    ):
        return {
            "code": "VALIDATION_ERROR",
            "message": "Email and password are required."
        }, 400

    if len(password) < 8:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Password must be at least 8 characters long."
        }, 400

    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        return {
            "code": "EMAIL_ALREADY_EXISTS",
            "message": "A user with that email already exists."
        }, 409

    password_hash = generate_password_hash(password)

    new_user = User(
        email=email,
        password_hash=password_hash
    )

    db.session.add(new_user)
    db.session.commit()

    return {
        "id": new_user.id,
        "email": new_user.email,
        "created_at": new_user.created_at.isoformat()
    }, 201


# User login route
@main_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    if data is None:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Email and password are required."
        }, 400

    email = data.get('email')
    password = data.get('password')

    if (
        not isinstance(email, str)
        or not email.strip()
        or not isinstance(password, str)
        or not password.strip()
    ):
        return {
            "code": "VALIDATION_ERROR",
            "message": "Email and password are required."
        }, 400

    user = User.query.filter_by(email=email).first()

    if not user or not check_password_hash(user.password_hash, password):
        return {
            "code": "INVALID_CREDENTIALS",
            "message": "Invalid email or password."
        }, 401

    secret_key = current_app.config["SECRET_KEY"]
    lifetime_minutes = current_app.config["ACCESS_TOKEN_LIFETIME_MINUTES"]

    expires_at = datetime.now(timezone.utc) + timedelta(minutes=lifetime_minutes)

    payload = {
        "sub": str(user.id),
        "role": "user",
        "exp": int(expires_at.timestamp())
    }

    token = jwt.encode(payload, secret_key, algorithm="HS256")

    return {
        "access_token": token
    }, 200


# Protected events route
@main_bp.route('/events', methods=['GET'])
@token_required
def get_events():
    events = []

    return {
        "events": events
    }, 200

@main_bp.route("/me", methods=["GET"])
@token_required
def get_me():
    user = User.query.get(g.user_id)

    if user is None:
        return {
            "code": "USER_NOT_FOUND",
            "message": "User not found."
        }, 404

    return {
        "id": user.id,
        "email": user.email, 
        "display_name": user.display_name,
        "created_at": user.created_at.isoformat()
    }, 200 

@main_bp.route("/me", methods=["PATCH"])
@token_required
def update_me():
    user = User.query.get(g.user_id)

    if user is None:
        return {
            "code": "USER_NOT_FOUND",
            "message": "User not found."
        }, 404

    data = request.get_json()

    if not data or not isinstance(data.get("display_name"), str):
        return {
            "code": "INVALID_INPUT",
            "message": "A valid display_name is required."
        }, 400

    user.display_name = data["display_name"].strip()
    db.session.commit()

    return {
        "id": user.id,
        "email": user.email,
        "display_name": user.display_name,
        "created_at": user.created_at.isoformat()
    }, 200