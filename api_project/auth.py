from flask import Blueprint, request, current_app
from datetime import datetime, timedelta, timezone
import jwt

from api_project.models import User
from api_project.extensions import db
from werkzeug.security import generate_password_hash, check_password_hash


auth_bp = Blueprint('auth', __name__)