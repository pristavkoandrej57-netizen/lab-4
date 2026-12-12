def find_unique(items):
    """Возвращает элементы списка, встречающиеся ровно один раз.

    Аргументы:
        items (list): исходный список элементов.

    Возвращает:
        list: новый список уникальных элементов в порядке их первого появления.
    """
    counts = {}
    for item in items:
        counts[item] = counts.get(item, 0) + 1

    return [item for item in items if counts[item] == 1]

