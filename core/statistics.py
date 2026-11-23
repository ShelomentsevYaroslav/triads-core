import numpy as np
import pandas as pd


def sigma_rejection_once(values: np.ndarray):
    values = values.copy()

    finite_mask = np.isfinite(values)
    data = values[finite_mask]

    if data.size == 0:
        return values, 0

    mean = data.mean()
    std = np.sqrt(np.mean((data - mean) ** 2))

    if not np.isfinite(std) or std == 0.0:
        return values, 0

    threshold = 3.0 * std
    rejected = 0

    for i in range(len(values)):
        if not np.isfinite(values[i]):
            continue
        if abs(values[i] - mean) > threshold:
            values[i] = np.nan
            rejected += 1

    return values, rejected


def sigma_rejection_iterative(values: np.ndarray, max_iter=10):
    values = values.copy()
    total_rejected = 0

    for _ in range(max_iter):
        values, rejected = sigma_rejection_once(values)
        total_rejected += rejected
        if rejected == 0:
            break

    return values, total_rejected


def apply_sigma_filter(df: pd.DataFrame, column="sigma", drop=False):
    if column not in df.columns:
        stats = {
            "total": len(df),
            "valid": len(df),
            "removed": 0,
            "removed_percent": 0.0,
            "finite_sigma": 0,
            "invalid_sigma": len(df),
        }
        return df.copy(), stats

    sigma = pd.to_numeric(df[column], errors="coerce").to_numpy(dtype=np.float64)

    finite_before = np.isfinite(sigma)
    finite_count_before = int(finite_before.sum())
    invalid_count_before = int(len(sigma) - finite_count_before)

    # Если sigma вообще не посчиталась, не сносим массив
    if finite_count_before == 0:
        out = df.copy()
        out[column + "_clean"] = np.nan
        stats = {
            "total": len(out),
            "valid": len(out),
            "removed": 0,
            "removed_percent": 0.0,
            "finite_sigma": 0,
            "invalid_sigma": invalid_count_before,
        }
        return out, stats

    sigma_clean, total_rejected = sigma_rejection_iterative(sigma)

    out = df.copy()
    out[column + "_clean"] = sigma_clean

    finite_after = np.isfinite(sigma_clean)
    valid_after = int(finite_after.sum())

    stats = {
        "total": len(out),
        "valid": valid_after if drop else len(out),
        "removed": total_rejected if drop else 0,
        "removed_percent": (total_rejected / len(out) * 100.0) if drop and len(out) > 0 else 0.0,
        "finite_sigma": finite_count_before,
        "invalid_sigma": invalid_count_before,
    }

    if drop:
        out = out.loc[finite_after].copy()

    return out, stats