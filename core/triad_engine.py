import numpy as np
from numba import njit


@njit(cache=True)
def compare(value, op, threshold):
    """
    op:
    0 -> <
    1 -> <=
    2 -> >
    3 -> >=
    """
    if op == 0:
        return value < threshold
    if op == 1:
        return value <= threshold
    if op == 2:
        return value > threshold
    if op == 3:
        return value >= threshold
    return False


@njit(cache=True)
def count_triads(
    x, y, h,
    indptr, indices,
    L_value, L_op,
    kink_value, kink_op,
    ratio_min, ratio_max,
    dh_factor, dh_op,
    require_center_between,
    max_local_candidates
):
    n = len(x)
    count = 0

    for i in range(n):
        start_i = indptr[i]
        end_i = indptr[i + 1]

        # ограничиваем локальный перебор
        local_count = end_i - start_i
        if local_count > max_local_candidates:
            end_i = start_i + max_local_candidates

        for a in range(start_i, end_i):
            j = indices[a]

            for b in range(a + 1, end_i):
                k = indices[b]

                dx = x[k] - x[j]
                dy = y[k] - y[j]

                L_sq = dx * dx + dy * dy
                if L_sq <= 0.0:
                    continue

                L = np.sqrt(L_sq)
                if not compare(L, L_op, L_value):
                    continue

                dx1 = x[i] - x[j]
                dy1 = y[i] - y[j]
                L1_sq = dx1 * dx1 + dy1 * dy1
                if L1_sq <= 0.0:
                    continue
                L1 = np.sqrt(L1_sq)

                dx2 = x[i] - x[k]
                dy2 = y[i] - y[k]
                L2_sq = dx2 * dx2 + dy2 * dy2
                if L2_sq <= 0.0:
                    continue
                L2 = np.sqrt(L2_sq)

                ratio = L1 / L2
                if ratio < ratio_min or ratio > ratio_max:
                    continue

                if require_center_between:
                    t = ((x[i] - x[j]) * dx + (y[i] - y[j]) * dy) / L_sq
                    if not (0.0 < t < 1.0):
                        continue

                S = abs(dx * (y[j] - y[i]) - (x[j] - x[i]) * dy) / L
                S_over_L = S / L

                if not compare(S_over_L, kink_op, kink_value):
                    continue

                base = L1 + L2
                if base <= 0.0:
                    continue

                hc = h[i]
                hl = h[j]
                hr = h[k]

                interp_h = hl + (hr - hl) * (L1 / base)
                delta_h = hc - interp_h

                # КЛЮЧЕВОЙ ФИКС:
                # отбор по модулю dH, как в VBA/по замечанию заказчика
                delta_h_abs = abs(delta_h)
                dh_threshold = L / dh_factor

                if not compare(delta_h_abs, dh_op, dh_threshold):
                    continue

                count += 1

    return count


@njit(cache=True)
def build_triads(
    x, y, h,
    indptr, indices,
    L_value, L_op,
    kink_value, kink_op,
    ratio_min, ratio_max,
    dh_factor, dh_op,
    require_center_between,
    triad_count,
    max_local_candidates
):
    """
    Каждая строка:
    [center_idx, left_idx, right_idx, L1, L2, L, S_over_L, ratio]
    """
    result = np.zeros((triad_count, 8), dtype=np.float32)

    n = len(x)
    pos = 0

    for i in range(n):
        start_i = indptr[i]
        end_i = indptr[i + 1]

        local_count = end_i - start_i
        if local_count > max_local_candidates:
            end_i = start_i + max_local_candidates

        for a in range(start_i, end_i):
            j = indices[a]

            for b in range(a + 1, end_i):
                k = indices[b]

                dx = x[k] - x[j]
                dy = y[k] - y[j]

                L_sq = dx * dx + dy * dy
                if L_sq <= 0.0:
                    continue

                L = np.sqrt(L_sq)
                if not compare(L, L_op, L_value):
                    continue

                dx1 = x[i] - x[j]
                dy1 = y[i] - y[j]
                L1_sq = dx1 * dx1 + dy1 * dy1
                if L1_sq <= 0.0:
                    continue
                L1 = np.sqrt(L1_sq)

                dx2 = x[i] - x[k]
                dy2 = y[i] - y[k]
                L2_sq = dx2 * dx2 + dy2 * dy2
                if L2_sq <= 0.0:
                    continue
                L2 = np.sqrt(L2_sq)

                ratio = L1 / L2
                if ratio < ratio_min or ratio > ratio_max:
                    continue

                if require_center_between:
                    t = ((x[i] - x[j]) * dx + (y[i] - y[j]) * dy) / L_sq
                    if not (0.0 < t < 1.0):
                        continue

                S = abs(dx * (y[j] - y[i]) - (x[j] - x[i]) * dy) / L
                S_over_L = S / L

                if not compare(S_over_L, kink_op, kink_value):
                    continue

                base = L1 + L2
                if base <= 0.0:
                    continue

                hc = h[i]
                hl = h[j]
                hr = h[k]

                interp_h = hl + (hr - hl) * (L1 / base)
                delta_h = hc - interp_h
                delta_h_abs = abs(delta_h)
                dh_threshold = L / dh_factor

                if not compare(delta_h_abs, dh_op, dh_threshold):
                    continue

                result[pos, 0] = i
                result[pos, 1] = j
                result[pos, 2] = k
                result[pos, 3] = L1
                result[pos, 4] = L2
                result[pos, 5] = L
                result[pos, 6] = S_over_L
                result[pos, 7] = ratio
                pos += 1

    return result[:pos]