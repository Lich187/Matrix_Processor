import sys
import os
import json
# Добавляем папку src в пути поиска модулей
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

from flask import Flask, request, jsonify, render_template
from database_models import db, MatrixRecord
from processing_module import calculate_row_products
from expert_system import run_expert_system

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = (
    'postgresql+psycopg://postgres:admin123@localhost:5432/matrix_db'
)
db.init_app(app)


# 1. GET - все записи
@app.route('/matrices', methods=['GET'])
def get_matrices():
    records = MatrixRecord.query.all()
    result = [
     {"id": r.id, "original": json.loads(r.original_matrix),
      "result": json.loads(r.processed_vector)} for r in records]
    return jsonify(result), 200


# 2. POST - добавить запись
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


# 3. PUT - обновить запись
@app.route('/matrices/<int:id>', methods=['PUT'])
def update_matrix(id):
    record = MatrixRecord.query.get_or_404(id)
    data = request.get_json()
    if not data or 'matrix' not in data:
        return jsonify({"error": "Нет поля matrix"}), 400
    matrix = data['matrix']
    vector = calculate_row_products(matrix)
    record.original_matrix = json.dumps(matrix)
    record.processed_vector = json.dumps(vector)
    db.session.commit()
    return jsonify({"message": "Обновлено", "result": vector}), 200


# 4. DELETE - удалить запись
@app.route('/matrices/<int:id>', methods=['DELETE'])
def delete_matrix(id):
    record = MatrixRecord.query.get_or_404(id)
    db.session.delete(record)
    db.session.commit()
    return jsonify({"message": "Удалено"}), 200


# 5. Веб-интерфейс
@app.route('/ui', methods=['GET', 'POST'])
def ui():
    result = None
    is_error = False
    if request.method == 'POST':
        matrix_str = request.form['matrix_input']
        try:
            matrix = json.loads(matrix_str)
            result = calculate_row_products(matrix)
            # Сохраняем результат в БД при вводе через форму!
            new_record = MatrixRecord(
                original_matrix=json.dumps(matrix),
                processed_vector=json.dumps(result))
            db.session.add(new_record)
            db.session.commit()
        except Exception as e:
            result = f"Ошибка: {e}"
            is_error = True

    # Получаем параметр сортировки из URL (например, ?sort=id)
    sort_type = request.args.get('sort', 'id')
    if sort_type == 'date':
        records = MatrixRecord.query.order_by(MatrixRecord.created_at.desc()).all()
    else:
        records = MatrixRecord.query.order_by(MatrixRecord.id.asc()).all()

    return render_template('index.html', result=result, records=records, is_error=is_error)


# 6. Интеграция с экспертной системой (Уровень 2)
@app.route('/recommend', methods=['POST'])
def recommend():
    data = request.get_json()

    # Теперь мы просим передать ID записи из базы данных
    if not data or 'record_id' not in data:
        return jsonify({"error": "Нужно передать record_id (ID записи из БД)"}), 400

    record_id = data['record_id']

    # Ищем матрицу в базе данных по ID (интеграция с ЛР5)
    record = MatrixRecord.query.get(record_id)
    if not record:
        return jsonify({"error": f"Запись с ID {record_id} не найдена в БД"}), 404

    # Достаем матрицу из БД (она хранится в виде строки JSON)
    matrix = json.loads(record.original_matrix)

    # Автоматически вычисляем факты для экспертной системы на основе данных из БД
    facts = {
        'size': len(matrix) * len(matrix[0]) if matrix else 0, # Кол-во элементов
        'secret': 2,  # Уровень секретности задаем фиксированно (например, средний)
        'is_square': len(matrix) == len(matrix[0]) if matrix else False # Квадратная ли матрица
    }

    # Передаем реальные факты из БД в экспертную систему
    recommendations, applied_rules = run_expert_system(facts)

    return jsonify({
        "record_id": record_id,
        "matrix_from_db": matrix,
        "recommendations": recommendations,
        "explanation": applied_rules
    }), 200


if __name__ == '__main__':
    app.run(debug=True, port=5000, use_reloader=False)
