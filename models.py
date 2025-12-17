from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Farmer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name_en = db.Column(db.String(100), nullable=False)
    name_te = db.Column(db.String(100), nullable=True)
    phone = db.Column(db.String(20), nullable=False)
    location_lat = db.Column(db.Float, nullable=False)
    location_lon = db.Column(db.Float, nullable=False)
    total_land_area = db.Column(db.Float, nullable=False)
    soil_type = db.Column(db.String(50), nullable=True) # New
    address = db.Column(db.String(200), nullable=True) # New (Replaces Irrigation)
    created_at = db.Column(db.DateTime, default=datetime.utcnow) # New for sorting
    status = db.Column(db.String(20), default='Idle')  # 'Active', 'Idle'
    
    crops = db.relationship('CropAssignment', backref='farmer', lazy=True)

class CropAssignment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, db.ForeignKey('farmer.id'), nullable=False)
    crop_name = db.Column(db.String(100), nullable=False)
    start_date = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow) # New for precise sorting
    estimated_harvest_date = db.Column(db.DateTime, nullable=True)
    expected_yield = db.Column(db.Float, nullable=True)
    decision_source = db.Column(db.String(50)) # 'Owner Manual', 'AI Recommendation'
