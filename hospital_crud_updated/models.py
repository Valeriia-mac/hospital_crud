from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    last_name = db.Column(db.String(100), nullable=False)
    first_name = db.Column(db.String(100), nullable=False)
    middle_name = db.Column(db.String(100))
    birth_date = db.Column(db.Date, nullable=False)
    address = db.Column(db.Text, nullable=False)
    examinations = db.relationship('Examination', backref='patient', lazy=True)


class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category_name = db.Column(db.String(100), nullable=False)
    examinations = db.relationship('Examination', backref='category', lazy=True)


class Examination(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    diagnosis = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(50), nullable=False)
    exam_date = db.Column(db.Date, default=datetime.utcnow)