from api_project.extensions import db 

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True) 

    email = db.Column(db.String(255), unique=True, nullable=False)  
    display_name = db.Column(db.String(100), nullable=True) 
    role = db.Column(db.String(20), nullable=False, default="user")
    password_hash = db.Column(db.String(255), nullable=False) 
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)  
    events = db.relationship("Event", back_populates="user")

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(255), nullable=False)
    seat_capacity = db.Column(db.Integer, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False) 
    user = db.relationship("User", back_populates="events")