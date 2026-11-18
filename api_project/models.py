from api_project.extensions import db 

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True) 

    email = db.Column(db.String(255), unique=True, nullable=False)  
    display_name = db.Column(db.String(100), nullable=True) 
    role = db.Column(db.String(20), nullable=False, default="user")
    password_hash = db.Column(db.String(255), nullable=False) 
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)