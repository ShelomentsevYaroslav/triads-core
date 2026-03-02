import numpy as np
from numba import njit


@njit
def count_triads(
    x,
    y,
    indptr,
    indices,
    Lmax,
    kink_max,
    asym_max,
    require_center_between
):
    """
    Первый проход: считаем количество валидных триад.
    CSR-формат соседей.
    """

    n = len(x)
    count = 0

    for i in range(n):

        start_i = indptr[i]
        end_i = indptr[i + 1]

        for a in range(start_i, end_i):
            j = indices[a]

            for b in range(a + 1, end_i):
                k = indices[b]

                # --- длина между крайними ---
                dx_jk = x[k] - x[j]
                dy_jk = y[k] - y[j]
                L = np.sqrt(dx_jk * dx_jk + dy_jk * dy_jk)

                if L > Lmax:
                    continue

                # --- центр между крайними ---
                if require_center_between:
                    denom = dx_jk * dx_jk + dy_jk * dy_jk
                    if denom == 0.0:
                        continue

                    t = ((x[i] - x[j]) * dx_jk +
                         (y[i] - y[j]) * dy_jk) / denom

                    if not (0.0 < t < 1.0):
                        continue

                # --- плечи ---
                dx_ij = x[i] - x[j]
                dy_ij = y[i] - y[j]
                L1 = np.sqrt(dx_ij * dx_ij + dy_ij * dy_ij)

                dx_ik = x[i] - x[k]
                dy_ik = y[i] - y[k]
                L2 = np.sqrt(dx_ik * dx_ik + dy_ik * dy_ik)

                if L1 == 0.0 or L2 == 0.0:
                    continue

                # --- асимметрия ---
                ratio = L1 if L1 < L2 else L2
                ratio /= L2 if L1 < L2 else L1

                if ratio >= asym_max:
                    continue

                # --- излом ---
                S = abs(dx_jk * (y[j] - y[i]) -
                        (x[j] - x[i]) * dy_jk) / L

                if (S / L) > kink_max:
                    continue

                count += 1

    return count
@njit
def build_triads(
    x,
    y,
    indptr,
    indices,
    Lmax,
    kink_max,
    asym_max,
    require_center_between,
    triad_count
):
    """
    Второй проход: строим массив триад.
    """

    result = np.zeros((triad_count, 8), dtype=np.float32)

    n = len(x)
    pos = 0

    for i in range(n):

        start_i = indptr[i]
        end_i = indptr[i + 1]

        for a in range(start_i, end_i):
            j = indices[a]

            for b in range(a + 1, end_i):
                k = indices[b]

                dx_jk = x[k] - x[j]
                dy_jk = y[k] - y[j]
                L = np.sqrt(dx_jk * dx_jk + dy_jk * dy_jk)

                if L > Lmax:
                    continue

                if require_center_between:
                    denom = dx_jk * dx_jk + dy_jk * dy_jk
                    if denom == 0.0:
                        continue

                    t = ((x[i] - x[j]) * dx_jk +
                         (y[i] - y[j]) * dy_jk) / denom

                    if not (0.0 < t < 1.0):
                        continue

                dx_ij = x[i] - x[j]
                dy_ij = y[i] - y[j]
                L1 = np.sqrt(dx_ij * dx_ij + dy_ij * dy_ij)

                dx_ik = x[i] - x[k]
                dy_ik = y[i] - y[k]
                L2 = np.sqrt(dx_ik * dx_ik + dy_ik * dy_ik)

                if L1 == 0.0 or L2 == 0.0:
                    continue

                ratio = L1 if L1 < L2 else L2
                ratio /= L2 if L1 < L2 else L1

                if ratio >= asym_max:
                    continue

                S = abs(dx_jk * (y[j] - y[i]) -
                        (x[j] - x[i]) * dy_jk) / L

                S_over_L = S / L

                if S_over_L > kink_max:
                    continue

                # --- запись ---
                result[pos, 0] = i
                result[pos, 1] = j
                result[pos, 2] = k
                result[pos, 3] = L1
                result[pos, 4] = L2
                result[pos, 5] = L
                result[pos, 6] = S_over_L
                result[pos, 7] = ratio

                pos += 1

    return result