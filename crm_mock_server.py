# crm_mock_server.py – Локальный эмулятор REST API CRM
# Используется для тестирования интеграции без реального портала Битрикс24
from http.server import BaseHTTPRequestHandler, HTTPServer
import json

# Имитация базы данных CRM: списки контактов и сделок
CRM_DB = {'contacts': [], 'deals': []}

class MockCRMHandler(BaseHTTPRequestHandler):
    def send_json(self, data: dict, status: int = 200):
        """Отправляет ответ в формате JSON с кодом состояния."""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False, indent=2).encode('utf-8'))

    def do_GET(self):
        """Обработка GET-запроса: возвращает статус сервера и базу данных."""
        self.send_json({'status': 'CRM Mock Server is running', 'database': CRM_DB})

    def do_POST(self):
        """Обработка POST-запроса: имитация методов CRM."""
        # Читаем тело запроса
        length = int(self.headers.get('Content-Length', 0))
        raw = self.rfile.read(length).decode('utf-8')
        payload = json.loads(raw) if raw else {}

        # Определяем метод по URL (например, crm.contact.add)
        method = self.path.strip('/').split('/')[-1].replace('.json', '')
        fields = payload.get('fields', payload)

        # Метод создания контакта
        if method == 'crm.contact.add':
            new_id = len(CRM_DB['contacts']) + 1
            record = {'ID': new_id, **fields}
            CRM_DB['contacts'].append(record)
            print(f'[CRM] Создан контакт ID={new_id}: {record}')
            self.send_json({'result': new_id})

        # Метод создания сделки
        elif method == 'crm.deal.add':
            new_id = len(CRM_DB['deals']) + 1
            record = {'ID': new_id, **fields}
            CRM_DB['deals'].append(record)
            print(f'[CRM] Создана сделка ID={new_id}: {record}')
            self.send_json({'result': new_id})

        # Метод получения списка контактов (для проверки дубликатов)
        elif method == 'crm.contact.list':
            self.send_json({'result': CRM_DB['contacts']})

        # Другие методы (заглушка)
        else:
            print(f'[CRM] Вызван метод {method}: {fields}')
            self.send_json({'result': 1, 'method': method})

if __name__ == '__main__':
    HOST, PORT = '127.0.0.1', 8080
    print(f'Запуск эмулятора CRM: http://{HOST}:{PORT}/rest/1/test/')
    HTTPServer((HOST, PORT), MockCRMHandler).serve_forever()
