from __future__ import annotations

import numpy as np
from scipy.spatial import cKDTree



def build_kdtree(x: np.ndarray, y: np.ndarray):
    points = np.column_stack((x, y))
    return cKDTree(points)



def build_neighbors_csr(
    tree: cKDTree,
    x: np.ndarray,
    y: np.ndarray,
    max_neighbors_per_point: int = 16,
):
    """
    Формирует CSR соседей по kNN.

    Почему так:
    - радиусный поиск на плотных данных взрывает число связей;
    - заказчику нужны десятки тысяч триад, а не сотни тысяч мусорных комбинаций;
    - kNN даёт контролируемую сложность.
    """
    n = len(x)
    if len(y) != n:
        raise ValueError("Массивы x и y должны иметь одинаковую длину")
    if n == 0:
        return np.zeros(1, dtype=np.int32), np.empty(0, dtype=np.int32)

    k = int(max(1, min(max_neighbors_per_point, max(1, n - 1))))
    points = np.column_stack((x, y))

    # query по всем точкам разом для cKDTree здесь безопасен: k фиксирован и мал
    dists, neigh = tree.query(points, k=k + 1, workers=-1)

    if k == 1:
        neigh = neigh.reshape(-1, 2)

    neigh = neigh[:, 1:]  # первый сосед — сама точка

    counts = np.full(n, k, dtype=np.int32)
    indptr = np.zeros(n + 1, dtype=np.int32)
    indptr[1:] = np.cumsum(counts, dtype=np.int32)

    indices = neigh.astype(np.int32, copy=False).reshape(-1)
    return indptr, indices
