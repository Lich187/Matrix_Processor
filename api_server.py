import sys
import os
# Добавляем путь к папке src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))


import json
from processing_module import calculate_row_products
from database_models import db, MatrixRecord
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql+psycopg://postgres:admin123@localhost:5432/matrix_db'
db.init_app(app)

# 1. API: Получить все записи (GET)


@app.route('/matrices', methods=['GET'])
def get_matrices():
    records = MatrixRecord.query.all()
    result = [{"id": r.id,
               "original": json.loads(r.original_matrix),
               "result": json.loads(r.processed_vector)} for r in records]
    return jsonify(result), 200

# 2. API: Добавить запись (POST)


@app.route('/matrices', methods=['POST'])
def add_matrix():
    data = request.get_json()
    if not data or 'matrix' not in data:
        return jsonify({"error": "Нет поля matrix"}), 400

    matrix = data['matrix']
    vector = calculate_row_products(matrix)

    new_record = MatrixRecord(
        original_matrix=json.dumps(matrix),
        processed_vector=json.dumps(vector))
    db.session.add(new_record)
    db.session.commit()

    return jsonify({"id": new_record.id, "result": vector}), 201

# 3. Веб-интерфейс (Загружает HTML из папки templates)


@app.route('/ui', methods=['GET', 'POST'])
def ui():
    result = None
    if request.method == 'POST':
        matrix_str = request.form['matrix_input']
        try:
            matrix = json.loads(matrix_str)
            result = calculate_row_products(matrix)
        except Exception as e:
            result = f"Ошибка ввода: {e}"
    # Flask сам найдет index.html в папке templates
    return render_template('index.html', result=result)


if __name__ == '__main__':
    app.run(debug=True, port=5000, use_reloader=False)
