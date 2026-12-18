"""Классификация точек на плоскости методом k ближайших соседей (ЛР № 1)."""

import json
from collections import Counter
from math import sqrt

DATA_FILE = "data.json"


def read_point(title):
    """Запрашивает координаты точки с клавиатуры и возвращает кортеж (x, y)."""
    print(title)
    while True:
        try:
            x = float(input("Введите координату точки по оси x: ").strip().replace(",", "."))
            y = float(input("Введите координату точки по оси y: ").strip().replace(",", "."))
            return (x, y)
        except ValueError:
            print("Ошибка: введите числовые координаты.")


def collect_points():
    """Диалог ввода обучающих точек. Возвращает словарь меток."""
    data = {}
    while True:
        point = read_point("Введите точку обучающей выборки.")
        while True:
            label = input("Введите метку класса объекта: ").strip()
            if label:
                break
            print("Ошибка: метка класса не может быть пустой.")
        data.setdefault(label, []).append(point)

        if len(data) < 2 or any(len(pts) < 3 for pts in data.values()):
            print("Необходимо минимум 2 метки классов и 3 точки на каждую метку.")
            continue

        answer = input("Добавить ещё одну точку? (y/n): ").strip().lower()
        if answer != "y":
            break
    return data


def read_k(total):
    """Запрашивает число ближайших соседей k (1 <= k <= total)."""
    while True:
        raw = input(f"Введите количество ближайших соседей k (1..{total}): ").strip()
        try:
            k = int(raw)
        except ValueError:
            print("Ошибка: введите целое число.")
            continue
        if 1 <= k <= total:
            return k
        print(f"Ошибка: k должно быть от 1 до {total}.")


def distance(p1, p2):
    """Вычисляет евклидово расстояние между двумя точками."""
    return sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)


def neighbours(data, unknown, k):
    """Возвращает k ближайших соседей в виде списка (расстояние, метка)."""
    items = []
    for label, points in data.items():
        for point in points:
            items.append((distance(unknown, point), label))
    items.sort(key=lambda item: item[0])
    return items[:k]


def predict(data, unknown, k):
    """Определяет метку класса точки по k ближайшим соседям."""
    nearest = neighbours(data, unknown, k)
    counts = Counter(label for _, label in nearest)
    max_votes = max(counts.values())
    tied = {label for label, count in counts.items() if count == max_votes}
    return next(label for _, label in nearest if label in tied)


def save_data(data, path):
    """Сохраняет выборку в JSON-файл."""
    plain = {label: [list(p) for p in points] for label, points in data.items()}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(plain, f, ensure_ascii=False)


def load_data(path):
    """Читает выборку из файла; None, если файла нет или он повреждён."""
    try:
        with open(path, encoding="utf-8") as f:
            raw = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return None
    return {label: [tuple(p) for p in points] for label, points in raw.items()}


def leave_one_out_accuracy(data):
    """Оценивает долю верных ответов при k = 1 методом исключения по одному."""
    total = 0
    correct = 0
    for true_label, points in data.items():
        for idx, point in enumerate(points):
            rest_data = {}
            for label, pts in data.items():
                if label == true_label:
                    filtered = pts[:idx] + pts[idx + 1 :]
                else:
                    filtered = list(pts)
                if filtered:
                    rest_data[label] = filtered
            if rest_data and predict(rest_data, point, 1) == true_label:
                correct += 1
            total += 1
    return (correct / total) * 100.0 if total else 0.0


def main():
    """Точка входа: ввод данных, классификация, вывод результата."""
    data = load_data(DATA_FILE)
    if data is not None:
        total = sum(len(p) for p in data.values())
        answer = input(
            f"Найдена сохранённая выборка ({total} точек). Использовать? (y/n): "
        )
        if answer.strip().lower() != "y":
            data = None
    if data is None:
        data = collect_points()
        save_data(data, DATA_FILE)
    total = sum(len(p) for p in data.values())
    print(f"Введено {total} точек, метки классов: {', '.join(sorted(set(data)))}")
    accuracy = leave_one_out_accuracy(data)
    print(f"Доля верных ответов при k = 1 (исключение по одному): {accuracy:.1f}%")
    unknown = read_point("Введите координаты точки неизвестного класса.")
    k = read_k(total)
    print(f"Ближайшие соседи точки {unknown}:")
    for d, label in neighbours(data, unknown, k):
        print(f"  расстояние {d:.2f} метка {label}")
    print("Предсказанная метка класса:", predict(data, unknown, k))


if __name__ == "__main__":
    main()
