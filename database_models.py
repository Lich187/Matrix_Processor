from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


# Сущность: Пользователь (User)
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False)

    # Связь: один пользователь может иметь много записей матриц
    records = db.relationship('MatrixRecord', backref='user', lazy=True)


# Сущность: Тип операции (OperationType)
class OperationType(db.Model):
    __tablename__ = 'operation_types'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)


# Сущность: Запись матрицы (MatrixRecord) - основная таблица
class MatrixRecord(db.Model):
    __tablename__ = 'matrix_records'
    id = db.Column(db.Integer, primary_key=True)

    # Внешние ключи (nullable=True для обратной совместимости)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    operation_id = db.Column(db.Integer, db.ForeignKey('operation_types.id'), nullable=True)

    original_matrix = db.Column(db.String(500), nullable=False)
    processed_vector = db.Column(db.String(500), nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
