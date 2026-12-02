import sys
import os
# Добавляем папку src в пути поиска модулей
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))


from flask import Flask
from database_models import db

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = (
    'postgresql+psycopg://postgres:admin123@localhost:5432/matrix_db'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

with app.app_context():
    db.create_all()
    print("База данных и таблицы успешно созданы!")
