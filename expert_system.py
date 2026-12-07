# expert_system.py – Продукционная экспертная система
# Вариант 8: Выбор алгоритма обработки матриц

def run_expert_system(facts: dict) -> tuple[list[str], list[str]]:
    """
    Механизм прямого вывода.
    Принимает рабочую память (словарь facts) с фактами от пользователя.
    Возвращает список рекомендаций и список сработавших правил (для объяснения).
    """
    recommendations = []
    applied_rules = []

    # Достаём факты
    size = facts.get('size', 0)
    secret_level = facts.get('secret', 0)
    is_square = facts.get('is_square', False)

    # ПРАВИЛО 1
    # Маленькая матрица (до 10 элементов)
    if size < 10:
        recommendations.append("Использовать простое транспонирование (быстро для малых матриц).")
        applied_rules.append("Правило 1: Матрица мала (< 10 элементов) -> Транспонирование.")

    # ПРАВИЛО 2
    # Большая И квадратная И секретная (уровень > 1)
    elif size >= 10 and is_square and secret_level > 1:
        recommendations.append("Использовать быстрое возведение в степень (матрица квадратная).")
        applied_rules.append("Правило 2: Матрица большая и квадратная -> Возведение в степень.")

    # ПРАВИЛО 3
    # Большая И НЕ квадратная И секретная (уровень > 1)
    elif size >= 10 and not is_square and secret_level > 1:
        recommendations.append("Использовать блочную обработку (матрица неквадратная).")
        applied_rules.append("Правило 3: Матрица большая и неквадратная -> Блочная обработка.")

    # ПРАВИЛО 4
    # Высокий уровень секретности (3) - добавляем шифрование к любой рекомендации
    if secret_level == 3:
        recommendations.append("Применить дополнительное шифрование (уровень секретности Высокий).")
        applied_rules.append("Правило 4: Уровень секретности 3 -> Шифрование.")

    # ПРАВИЛО 5
    # Средний уровень секретности (2) - добавляем контрольную сумму
    elif secret_level == 2:
        recommendations.append("Добавить контрольную сумму (уровень секретности Средний).")
        applied_rules.append("Правило 5: Уровень секретности 2 -> Контрольная сумма.")

    # ПРАВИЛО 6
    # Если ни одно правило выше не добавило рекомендаций (например, большая матрица + низкая секретность)
    if not recommendations:
        recommendations.append("Оставить матрицу без изменений (стандартная обработка).")
        applied_rules.append("Правило 6: Отклонений не выявлено -> Стандартная обработка.")

    return recommendations, applied_rules


if __name__ == '__main__':
    print("Экспертная система: Выбор алгоритма обработки матриц")

    current_facts = {
        'size': int(input("Введите количество элементов в матрице: ")),
        'secret': int(input("Введите уровень секретности (1-3): ")),
        'is_square': input("Матрица квадратная? (да/нет): ").lower() == 'да'
    }

    print("\nРекомендации системы")
    result, explanation = run_expert_system(current_facts)

    for item in result:
        print(f"• {item}")

    print("\nОбъяснение вывода (цепочка правил)")
    for step in explanation:
        print(f"  {step}")
