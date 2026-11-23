import os
import numpy as np
import pandas as pd

from core.geodesy import compute_gamma_geodesy


def _get_numeric_array(df: pd.DataFrame, col: str):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=np.float64)


def _has_meaningful(arr):
    return arr is not None and np.isfinite(arr).any()


def build_compact_dataframe(triads, df):
    """
    Экспорт в "длинном" формате:
    1 триада = 3 строки (left / center / right)

    Это ближе к формату исходного файла и не раздувает таблицу по ширине.
    """
    if triads.shape[0] == 0:
        return pd.DataFrame(columns=[
            "triad_id", "role", "pk", "X", "Y", "H",
            "G_n", "G_buge", "PR", "gamma",
            "L1", "L2", "L", "ratio", "S_over_L",
            "dH", "abs_dH", "dG", "dGbuge", "dPR", "d_gamma",
            "sigma", "sigma_clean"
        ])

    center_idx = triads[:, 0].astype(np.int32)
    left_idx = triads[:, 1].astype(np.int32)
    right_idx = triads[:, 2].astype(np.int32)

    L1 = triads[:, 3].astype(np.float64)
    L2 = triads[:, 4].astype(np.float64)
    L = triads[:, 5].astype(np.float64)

    if triads.shape[1] >= 8:
        S_over_L = triads[:, 6].astype(np.float64)
        ratio = triads[:, 7].astype(np.float64)
    else:
        S_over_L = np.full(len(center_idx), np.nan, dtype=np.float64)
        ratio = np.full(len(center_idx), np.nan, dtype=np.float64)

    pk = df["pk"].to_numpy()
    X = pd.to_numeric(df["X"], errors="coerce").to_numpy(dtype=np.float64)
    Y = pd.to_numeric(df["Y"], errors="coerce").to_numpy(dtype=np.float64)
    H = pd.to_numeric(df["H"], errors="coerce").to_numpy(dtype=np.float64)

    G_n = _get_numeric_array(df, "G_n")
    G_buge = _get_numeric_array(df, "G_buge")
    PR = _get_numeric_array(df, "PR")

    Xc, Yc, Hc = X[center_idx], Y[center_idx], H[center_idx]
    Xl, Yl, Hl = X[left_idx], Y[left_idx], H[left_idx]
    Xr, Yr, Hr = X[right_idx], Y[right_idx], H[right_idx]

    base = L1 + L2
    base_safe = np.where(np.abs(base) < 1e-12, np.nan, base)

    # dH
    interp_H = Hl + (Hr - Hl) * (L1 / base_safe)
    dH = Hc - interp_H
    abs_dH = np.abs(dH)

    # dG по G_n
    if _has_meaningful(G_n):
        Gn_c = G_n[center_idx]
        Gn_l = G_n[left_idx]
        Gn_r = G_n[right_idx]
        interp_Gn = Gn_l + (Gn_r - Gn_l) * (L1 / base_safe)
        dG = Gn_c - interp_Gn
    else:
        Gn_c = np.full(len(center_idx), np.nan)
        Gn_l = np.full(len(center_idx), np.nan)
        Gn_r = np.full(len(center_idx), np.nan)
        dG = np.full(len(center_idx), np.nan)

    # dGbuge
    if _has_meaningful(G_buge):
        Gb_c = G_buge[center_idx]
        Gb_l = G_buge[left_idx]
        Gb_r = G_buge[right_idx]
        interp_Gb = Gb_l + (Gb_r - Gb_l) * (L1 / base_safe)
        dGbuge = Gb_c - interp_Gb
    else:
        Gb_c = np.full(len(center_idx), np.nan)
        Gb_l = np.full(len(center_idx), np.nan)
        Gb_r = np.full(len(center_idx), np.nan)
        dGbuge = np.full(len(center_idx), np.nan)

    # dPR
    if _has_meaningful(PR):
        PR_c = PR[center_idx]
        PR_l = PR[left_idx]
        PR_r = PR[right_idx]
        interp_PR = PR_l + (PR_r - PR_l) * (L1 / base_safe)
        dPR = PR_c - interp_PR
    else:
        PR_c = np.full(len(center_idx), np.nan)
        PR_l = np.full(len(center_idx), np.nan)
        PR_r = np.full(len(center_idx), np.nan)
        dPR = np.full(len(center_idx), np.nan)

    # gamma по координатам
    gamma_center = np.array(
        [compute_gamma_geodesy(x, y) for x, y in zip(Xc, Yc)],
        dtype=np.float64
    )
    gamma_left = np.array(
        [compute_gamma_geodesy(x, y) for x, y in zip(Xl, Yl)],
        dtype=np.float64
    )
    gamma_right = np.array(
        [compute_gamma_geodesy(x, y) for x, y in zip(Xr, Yr)],
        dtype=np.float64
    )

    gamma_interp = gamma_left + (gamma_right - gamma_left) * (L1 / base_safe)
    d_gamma = gamma_center - gamma_interp

    # sigma: используем ветку без PR, если PR отсутствует или пустая
    denom = 0.0419 * dH
    denom = np.where(np.abs(denom) < 1e-12, np.nan, denom)

    sigma = np.full(len(center_idx), np.nan, dtype=np.float64)
    has_dg = np.isfinite(dG)

    sigma[has_dg] = ((0.3086 * dH[has_dg]) + (dG[has_dg] - d_gamma[has_dg])) / denom[has_dg]

    # В long-формате повторяем расчётные поля на все 3 строки,
    # чтобы фильтрация/сортировка не сносила left/right строки отдельно.
    rows = []
    triad_ids = np.arange(1, len(center_idx) + 1, dtype=np.int64)

    for idx in range(len(center_idx)):
        common = {
            "triad_id": triad_ids[idx],
            "L1": L1[idx],
            "L2": L2[idx],
            "L": L[idx],
            "ratio": ratio[idx],
            "S_over_L": S_over_L[idx],
            "dH": dH[idx],
            "abs_dH": abs_dH[idx],
            "dG": dG[idx],
            "dGbuge": dGbuge[idx],
            "dPR": dPR[idx],
            "d_gamma": d_gamma[idx],
            "sigma": sigma[idx],
        }

        rows.append({
            **common,
            "role": "left",
            "pk": pk[left_idx[idx]],
            "X": Xl[idx],
            "Y": Yl[idx],
            "H": Hl[idx],
            "G_n": Gn_l[idx],
            "G_buge": Gb_l[idx],
            "PR": PR_l[idx],
            "gamma": gamma_left[idx],
        })

        rows.append({
            **common,
            "role": "center",
            "pk": pk[center_idx[idx]],
            "X": Xc[idx],
            "Y": Yc[idx],
            "H": Hc[idx],
            "G_n": Gn_c[idx],
            "G_buge": Gb_c[idx],
            "PR": PR_c[idx],
            "gamma": gamma_center[idx],
        })

        rows.append({
            **common,
            "role": "right",
            "pk": pk[right_idx[idx]],
            "X": Xr[idx],
            "Y": Yr[idx],
            "H": Hr[idx],
            "G_n": Gn_r[idx],
            "G_buge": Gb_r[idx],
            "PR": PR_r[idx],
            "gamma": gamma_right[idx],
        })

    result = pd.DataFrame(rows)

    ordered_cols = [
        "triad_id", "role",
        "pk", "X", "Y", "H", "G_n", "G_buge", "PR", "gamma",
        "L1", "L2", "L", "ratio", "S_over_L",
        "dH", "abs_dH", "dG", "dGbuge", "dPR", "d_gamma", "sigma"
    ]
    return result[ordered_cols]


def export_to_csv(df, path):
    """
    Совместимость со старым именем:
    - если path оканчивается на .xlsx/.xlsm/.xls -> сохраняем настоящий Excel
    - иначе сохраняем CSV
    """
    lower = path.lower()

    if lower.endswith((".xlsx", ".xlsm", ".xls")):
        df.to_excel(path, index=False)
        return

    if not lower.endswith(".csv"):
        path += ".csv"

    df.to_csv(
        path,
        sep=";",
        index=False,
        float_format="%.6f",
        encoding="utf-8-sig"
    )


def export_to_table(df, path):
    export_to_csv(df, path)