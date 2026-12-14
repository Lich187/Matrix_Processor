# crm_client.py – Модуль интеграции с CRM (Вариант 8: защита персональных данных)
import json
import logging
import requests

# Настройка логирования (Уровень 2): все действия пишутся в файл crm_sync.log
logging.basicConfig(
    filename='crm_sync.log',
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    encoding='utf-8'
)


def load_config(path: str = 'config.json') -> str:
    """Загружает URL вебхука CRM из файла конфигурации."""
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data['crm_webhook_url'].rstrip('/')


def mask_personal_data(client: dict) -> dict:
    """
    Задача Варианта 8: Защита персональных данных перед отправкой в CRM.
    Маскируем телефон (оставляем последние 4 цифры) и email (частично).
    """
    masked = client.copy()

    # Маскировка телефона: +79001234567 -> ***4567
    phone = masked.get('phone', '')
    if phone and len(phone) >= 4:
        masked['phone'] = '***' + phone[-4:]

    # Маскировка email: ivan.petrov@example.com -> i***@example.com
    email = masked.get('email', '')
    if email and '@' in email:
        name, domain = email.split('@', 1)
        masked['email'] = name[0] + '***@' + domain

    logging.info(f'Персональные данные замаскированы: {masked}')
    return masked


def is_duplicate_contact(webhook_url: str, last_name: str) -> bool:
    """
    Уровень 2: Реальная защита от дубликатов.
    Отправляет запрос к CRM для получения списка контактов и проверяет фамилию.
    """
    url = f'{webhook_url}/crm.contact.list.json'
    try:
        response = requests.post(url, json={}, timeout=10)
        response.raise_for_status()
        data = response.json()
        contacts = data.get('result', [])
        for contact in contacts:
            if contact.get('LAST_NAME') == last_name:
                logging.info(f'Найден дубликат контакта с фамилией: {last_name}')
                return True
        return False
    except Exception as e:
        logging.error(f'Ошибка проверки дубликата: {e}')
        return False


def call_crm_method(webhook_url: str, method: str, payload: dict):
    """Отправляет POST-запрос к методу REST API CRM с обработкой ошибок."""
    url = f'{webhook_url}/{method}.json'
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        result = response.json()
        logging.info(f'Успешный вызов CRM ({method}): {result}')
        return result
    except requests.exceptions.RequestException as err:
        # Обработка ошибок соединения (try-except)
        logging.error(f'Ошибка при обращении к CRM ({method}): {err}')
        print(f'Ошибка соединения с CRM: {err}')
        return None


def create_contact_and_deal(webhook_url: str, client: dict, order: dict):
    """Создание контакта (с защитой данных) и сделки в CRM."""
    print('Операция 1: Создание контакта в CRM...')

    # Проверка на дубликат (Уровень 2)
    if is_duplicate_contact(webhook_url, client['last_name']):
        print('Контакт уже существует в CRM. Пропускаем создание.')
        return

    # Применяем защиту персональных данных (Вариант 8)
    safe_client = mask_personal_data(client)

    # Формируем данные для создания контакта
    contact_data = {
        'fields': {
            'NAME': safe_client['name'],
            'LAST_NAME': safe_client['last_name'],
            'PHONE': [{'VALUE': safe_client['phone'], 'VALUE_TYPE': 'WORK'}],
            'EMAIL': [{'VALUE': safe_client['email'], 'VALUE_TYPE': 'WORK'}]
        }
    }
    contact_res = call_crm_method(webhook_url, 'crm.contact.add', contact_data)
    if not contact_res:
        return

    contact_id = contact_res.get('result')
    print(f'Контакт создан в CRM. ID контакта: {contact_id}')

    print('Операция 2: Создание сделки...')
    # Создаем сделку, привязанную к контакту
    deal_data = {
        'fields': {
            'TITLE': f"Заказ №{order['id']} ({order['product']})",
            'OPPORTUNITY': order['amount'],
            'CURRENCY_ID': 'RUB',
            'CONTACT_ID': contact_id
        }
    }
    deal_res = call_crm_method(webhook_url, 'crm.deal.add', deal_data)
    if deal_res:
        print(f'Сделка успешно создана! ID сделки: {deal_res.get("result")}')

if __name__ == '__main__':
    # Данные из нашего сквозного проекта (Матричный процессор)
    # Вместо имени клиента — название операции/пользователя
    matrix_client = {
        'name': 'Пользователь Матричного процессора',
        'last_name': 'Тестовый',
        'phone': '+79001234567',
        'email': 'matrix.user@example.com'
    }
    # Вместо заказа — информация о вычислении матрицы
    matrix_order = {
        'id': 1,
        'product': 'Обработка матрицы [[2, 3], [4, 5]]',
        'amount': 0
    }

    print('Запуск интеграции с CRM (Матричный процессор)')
    CRM_URL = load_config()
    create_contact_and_deal(CRM_URL, matrix_client, matrix_order)
