import sys
import os
# Добавляем папку src в пути поиска, чтобы Python нашёл модули
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

from flask import Flask
from database_models import db, MatrixRecord
from processing_module import calculate_row_products
import json

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql+psycopg://postgres:admin123@localhost:5432/matrix_db'
db.init_app(app)

with app.app_context():
    # Берём матрицу для теста
    matrix = [[1, 2, 3], [4, 5, 6]]
    vector = calculate_row_products(matrix)
    # Создаём запись в базе данных
    record = MatrixRecord(
        original_matrix=json.dumps(matrix),
        processed_vector=json.dumps(vector)
    )
    db.session.add(record)
    db.session.commit()
    print("Тестовые данные добавлены в базу данных!")
