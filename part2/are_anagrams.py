def are_anagrams(a, b):
    """Проверяет, являются ли две строки анаграммами.

    Аргументы:
        a (str): первая строка.
        b (str): вторая строка.

    Возвращает:
        bool: True, если строки состоят из одинаковых букв с равным
        числом повторений (без учёта регистра), но в разном порядке.
    """
    first = a.lower()
    second = b.lower()

    if first == second:
        return False

    return sorted(first) == sorted(second)
