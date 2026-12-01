from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Модель для хранения матриц и результатов


class MatrixRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original_matrix = db.Column(db.String(500), nullable=False)
    processed_vector = db.Column(db.String(500), nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
