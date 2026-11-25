
from flask import Blueprint, request, current_app, g
from datetime import datetime, timedelta, timezone
from functools import wraps
import jwt

from api_project.models import User
from api_project.extensions import db
from werkzeug.security import generate_password_hash, check_password_hash 
from api_project.models import User, Event
from datetime import datetime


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

@main_bp.route("/events", methods=["POST"])
@token_required
def create_event():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {
            "code": "VALIDATION_ERROR",
            "message": "Request body must be valid JSON."
        }, 400

    title = data.get("title")
    date = data.get("date")
    location = data.get("location")
    seat_capacity = data.get("seat_capacity")

    if not isinstance(title, str) or not title.strip():
        return {
            "code": "VALIDATION_ERROR",
            "message": "Title is required and must be a non-empty string."
        }, 400

    if not isinstance(date, str):
        return {
            "code": "VALIDATION_ERROR",
            "message": "Date is required and must be a valid date."
        }, 400

    try:
        event_date = datetime.fromisoformat(date)
    except ValueError:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Date must use a valid ISO format."
        }, 400

    if not isinstance(location, str) or not location.strip():
        return {
            "code": "VALIDATION_ERROR",
            "message": "Location is required and must be a non-empty string."
        }, 400

    if seat_capacity is not None:
        if isinstance(seat_capacity, bool) or not isinstance(seat_capacity, int) or seat_capacity < 0:
            return {
                "code": "VALIDATION_ERROR",
                "message": "Seat capacity must be a non-negative integer."
            }, 400

    event = Event(
        title=title.strip(),
        date=event_date,
        location=location.strip(),
        seat_capacity=seat_capacity,
        user_id=g.user_id
    )

    db.session.add(event)
    db.session.commit()

    return {
        "id": event.id,
        "title": event.title,
        "date": event.date.isoformat(),
        "location": event.location,
        "seat_capacity": event.seat_capacity,
        "user_id": event.user_id
    }, 201

@main_bp.route("/events", methods=["GET"])
@token_required
def list_events():
    page_str = request.args.get("page", "1")
    per_page_str = request.args.get("per_page", "10")

    try:
        page = int(page_str)
        per_page = int(per_page_str)
    except ValueError:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Page and per_page must be integers."
        }, 400

    if page < 1:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Page must be a positive integer."
        }, 400

    if per_page < 1 or per_page > 50:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Per_page must be between 1 and 50."
        }, 400

    base_query = Event.query.filter_by(user_id=g.user_id).order_by(Event.id)

    total = base_query.count()

    pagination = base_query.paginate(page=page, per_page=per_page, error_out=False)

    return {
        "events": [
            {
                "id": event.id,
                "title": event.title,
                "date": event.date.isoformat(),
                "location": event.location,
                "seat_capacity": event.seat_capacity,
                "user_id": event.user_id
            }
            for event in pagination.items
        ],
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": pagination.pages
    }, 200

@main_bp.route("/events/<int:event_id>", methods=["GET"])
@token_required
def get_event(event_id):
    event = Event.query.filter_by(id=event_id).first()

    if event is None:
        return {
            "code": "NOT_FOUND",
            "message": "Event not found."
        }, 404

    if event.user_id != g.user_id:
        return {
            "code": "FORBIDDEN",
            "message": "You do not have permission to view this event."
        }, 403
    
    return {
        "id": event.id,
        "title": event.title,
        "date": event.date.isoformat(),
        "location": event.location,
        "seat_capacity": event.seat_capacity,
        "user_id": event.user_id
    }, 200  

@main_bp.route("/events/<int:event_id>", methods=["PATCH"])
@token_required
def update_event(event_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {
            "code": "VALIDATION_ERROR",
            "message": "Request body must be valid JSON."
        }, 400

    event = Event.query.filter_by(id=event_id).first()

    if event is None:
        return {
            "code": "NOT_FOUND",
            "message": "Event not found."
        }, 404

    if event.user_id != g.user_id:
        return {
            "code": "FORBIDDEN",
            "message": "You do not have permission to update this event."
        }, 403

    if "title" in data:
        event.title = data["title"]

    if "date" in data:
        try:
            event.date = datetime.fromisoformat(data["date"])
        except (ValueError, TypeError):
            return {
                "code": "VALIDATION_ERROR",
                "message": "Date must use a valid ISO format."
            }, 400

    db.session.commit()

    return {
        "id": event.id,
        "title": event.title,
        "date": event.date.isoformat(),
        "location": event.location,
        "seat_capacity": event.seat_capacity,
        "user_id": event.user_id
    }, 200

@main_bp.route("/events/<int:event_id>", methods=["DELETE"])
@token_required
def delete_event(event_id):
    event = Event.query.filter_by(id=event_id).first()

    if event is None:
        return {
            "code": "NOT_FOUND",
            "message": "Event not found."
        }, 404

    if event.user_id != g.user_id:
        return {
            "code": "FORBIDDEN",
            "message": "You do not have permission to delete this event."
        }, 403
    
    db.session.delete(event)
    db.session.commit()
    return "", 204 