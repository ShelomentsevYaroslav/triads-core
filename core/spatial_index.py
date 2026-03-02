import numpy as np
from scipy.spatial import cKDTree


def build_kdtree(x: np.ndarray, y: np.ndarray):
    points = np.column_stack((x, y))
    return cKDTree(points)


def build_neighbors_csr(tree, x, y, radius: float):
    """
    Возвращает соседей в формате CSR:
    indptr, indices
    """

    points = np.column_stack((x, y))
    raw_neighbors = tree.query_ball_point(points, r=radius)

    n = len(raw_neighbors)

    # считаем общее количество соседей (без самой точки)
    total = 0
    for i in range(n):
        for j in raw_neighbors[i]:
            if j != i:
                total += 1

    indices = np.empty(total, dtype=np.int32)
    indptr = np.zeros(n + 1, dtype=np.int32)

    pos = 0
    for i in range(n):
        indptr[i] = pos
        for j in raw_neighbors[i]:
            if j != i:
                indices[pos] = j
                pos += 1

    indptr[n] = pos

    return indptr, indices