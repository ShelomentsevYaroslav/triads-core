import numpy as np


def distance(x1, y1, x2, y2):
    return np.sqrt((x2 - x1)**2 + (y2 - y1)**2)


def center_between(xj, yj, xi, yi, xk, yk):
    """
    Проверяет, лежит ли центральная точка между крайними
    по проекции на отрезок.
    Возвращает t.
    """

    vx = xk - xj
    vy = yk - yj

    denom = vx * vx + vy * vy
    if denom == 0:
        return False, 0.0

    t = ((xi - xj) * vx + (yi - yj) * vy) / denom

    return (0.0 < t < 1.0), t


def compute_S_over_L(xj, yj, xi, yi, xk, yk):
    """
    Вычисляет S/L.
    """

    L = np.sqrt((xk - xj)**2 + (yk - yj)**2)
    if L == 0:
        return 0.0

    # формула расстояния от точки до прямой
    S = abs((xk - xj)*(yj - yi) - (xj - xi)*(yk - yj)) / L

    return S / L