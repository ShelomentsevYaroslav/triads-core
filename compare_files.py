import os
from pathlib import Path
from typing import List, Tuple

import numpy as np
import pandas as pd


# -----------------------------
# НАСТРОЙКИ
# -----------------------------
FILE_1 = "FILE_1.xlsx"
FILE_2 = "FILE_2.csv"

OUT_DIR = Path("compare_report")
OUT_DIR.mkdir(exist_ok=True)

KEY_CANDIDATES = [
    ["triad_id", "role", "pk"],
    ["triad_id", "role"],
    ["triad_id"],
    ["pk", "role"],
    ["pk"],
]

ABS_TOL = 1e-6


# -----------------------------
# ЗАГРУЗКА
# -----------------------------
def load_table(path: str) -> pd.DataFrame:
    path_lower = path.lower()
    if path_lower.endswith(".csv"):
        return pd.read_csv(path, sep=None, engine="python")
    if path_lower.endswith((".xlsx", ".xls", ".xlsm")):
        return pd.read_excel(path)
    raise ValueError(f"Неподдерживаемый формат файла: {path}")


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()

    aliases = {
        "triad_id": "triad_id",
        "role": "role",
        "pk": "pk",
        "x": "X",
        "y": "Y",
        "h": "H",
        "g_n": "G_n",
        "g_buge": "G_buge",
        "pr": "PR",
        "gamma": "gamma",
        "dh": "dH",
        "abs_dh": "abs_dH",
        "dg": "dG",
        "dgbuge": "dGbuge",
        "dpr": "dPR",
        "d_gamma": "d_gamma",
        "sigma": "sigma",
        "sigma_clean": "sigma_clean",
    }

    cleaned = []
    for c in out.columns:
        name = str(c).replace("\ufeff", "").strip()
        key = name.lower()
        cleaned.append(aliases.get(key, name))

    out.columns = cleaned
    return out


# -----------------------------
# СЛУЖЕБНОЕ
# -----------------------------
def pick_keys(df1: pd.DataFrame, df2: pd.DataFrame) -> List[str]:
    for keys in KEY_CANDIDATES:
        if all(k in df1.columns for k in keys) and all(k in df2.columns for k in keys):
            return keys
    return []


def numeric_columns(df1: pd.DataFrame, df2: pd.DataFrame, exclude: List[str]) -> List[str]:
    common = sorted(set(df1.columns).intersection(df2.columns))
    result = []
    for col in common:
        if col in exclude:
            continue
        s1 = pd.to_numeric(df1[col], errors="coerce")
        s2 = pd.to_numeric(df2[col], errors="coerce")
        if s1.notna().any() or s2.notna().any():
            result.append(col)
    return result


def sign_stats(series: pd.Series) -> dict:
    s = pd.to_numeric(series, errors="coerce")
    return {
        "count": int(s.notna().sum()),
        "positive": int((s > 0).sum()),
        "negative": int((s < 0).sum()),
        "zero": int((s == 0).sum()),
        "nan": int(s.isna().sum()),
    }


def save_df(df: pd.DataFrame, name: str) -> None:
    csv_path = OUT_DIR / f"{name}.csv"
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")


# -----------------------------
# СРАВНЕНИЕ СТРУКТУРЫ
# -----------------------------
def compare_structure(df1: pd.DataFrame, df2: pd.DataFrame, file1: str, file2: str) -> pd.DataFrame:
    cols1 = set(df1.columns)
    cols2 = set(df2.columns)

    rows = [
        {"metric": "file_1", "value": file1},
        {"metric": "file_2", "value": file2},
        {"metric": "rows_file_1", "value": len(df1)},
        {"metric": "rows_file_2", "value": len(df2)},
        {"metric": "cols_file_1", "value": len(df1.columns)},
        {"metric": "cols_file_2", "value": len(df2.columns)},
        {"metric": "only_in_file_1", "value": ", ".join(sorted(cols1 - cols2))},
        {"metric": "only_in_file_2", "value": ", ".join(sorted(cols2 - cols1))},
        {"metric": "common_columns", "value": ", ".join(sorted(cols1 & cols2))},
    ]
    return pd.DataFrame(rows)


# -----------------------------
# СРАВНЕНИЕ ПО КЛЮЧАМ
# -----------------------------
def compare_by_keys(df1: pd.DataFrame, df2: pd.DataFrame, keys: List[str]) -> Tuple[pd.DataFrame, pd.DataFrame]:
    common_cols = sorted(set(df1.columns).intersection(df2.columns))
    compare_cols = [c for c in common_cols if c not in keys]

    a = df1.copy()
    b = df2.copy()

    merged = a.merge(
        b,
        on=keys,
        how="outer",
        suffixes=("_f1", "_f2"),
        indicator=True
    )

    presence = merged[keys + ["_merge"]].copy()

    diffs = []
    for col in compare_cols:
        c1 = f"{col}_f1"
        c2 = f"{col}_f2"

        s1_num = pd.to_numeric(merged[c1], errors="coerce")
        s2_num = pd.to_numeric(merged[c2], errors="coerce")

        numeric_like = s1_num.notna().any() or s2_num.notna().any()

        if numeric_like:
            abs_diff = (s1_num - s2_num).abs()
            row = {
                "column": col,
                "matched_rows": int((merged["_merge"] == "both").sum()),
                "non_nan_pairs": int((s1_num.notna() & s2_num.notna()).sum()),
                "nan_mismatch": int(((s1_num.notna() ^ s2_num.notna())).sum()),
                "changed_gt_tol": int((abs_diff > ABS_TOL).sum()),
                "max_abs_diff": float(np.nanmax(abs_diff)) if abs_diff.notna().any() else np.nan,
                "mean_abs_diff": float(np.nanmean(abs_diff)) if abs_diff.notna().any() else np.nan,
            }
        else:
            same = (merged[c1].astype(str) == merged[c2].astype(str))
            both = merged["_merge"] == "both"
            row = {
                "column": col,
                "matched_rows": int(both.sum()),
                "non_nan_pairs": int(both.sum()),
                "nan_mismatch": int(0),
                "changed_gt_tol": int((both & ~same).sum()),
                "max_abs_diff": np.nan,
                "mean_abs_diff": np.nan,
            }

        diffs.append(row)

    return presence, pd.DataFrame(diffs).sort_values(["changed_gt_tol", "column"], ascending=[False, True])


# -----------------------------
# ОБЩИЕ ЧИСЛОВЫЕ СРАВНЕНИЯ БЕЗ КЛЮЧЕЙ
# -----------------------------
def compare_numeric_distributions(df1: pd.DataFrame, df2: pd.DataFrame, cols: List[str]) -> pd.DataFrame:
    rows = []

    for col in cols:
        s1 = pd.to_numeric(df1[col], errors="coerce")
        s2 = pd.to_numeric(df2[col], errors="coerce")

        row = {
            "column": col,
            "count_f1": int(s1.notna().sum()),
            "count_f2": int(s2.notna().sum()),
            "mean_f1": float(s1.mean()) if s1.notna().any() else np.nan,
            "mean_f2": float(s2.mean()) if s2.notna().any() else np.nan,
            "std_f1": float(s1.std(ddof=0)) if s1.notna().any() else np.nan,
            "std_f2": float(s2.std(ddof=0)) if s2.notna().any() else np.nan,
            "min_f1": float(s1.min()) if s1.notna().any() else np.nan,
            "min_f2": float(s2.min()) if s2.notna().any() else np.nan,
            "max_f1": float(s1.max()) if s1.notna().any() else np.nan,
            "max_f2": float(s2.max()) if s2.notna().any() else np.nan,
        }
        rows.append(row)

    return pd.DataFrame(rows)


# -----------------------------
# СПЕЦПРОВЕРКИ ДЛЯ dH / dG / gamma / sigma
# -----------------------------
def compare_special_columns(df1: pd.DataFrame, df2: pd.DataFrame) -> pd.DataFrame:
    special_cols = ["dH", "dG", "dGbuge", "d_gamma", "gamma", "sigma", "sigma_clean"]
    rows = []

    for col in special_cols:
        if col in df1.columns:
            s1 = sign_stats(df1[col])
            rows.append({"file": "file_1", "column": col, **s1})

        if col in df2.columns:
            s2 = sign_stats(df2[col])
            rows.append({"file": "file_2", "column": col, **s2})

    return pd.DataFrame(rows)


# -----------------------------
# MAIN
# -----------------------------
def main():
    df1 = normalize_columns(load_table(FILE_1))
    df2 = normalize_columns(load_table(FILE_2))

    structure = compare_structure(df1, df2, FILE_1, FILE_2)
    save_df(structure, "01_structure")

    keys = pick_keys(df1, df2)
    print("Выбранные ключи:", keys if keys else "не найдены")

    special = compare_special_columns(df1, df2)
    save_df(special, "02_special_signs")

    num_cols = numeric_columns(df1, df2, exclude=keys)
    distr = compare_numeric_distributions(df1, df2, num_cols)
    save_df(distr, "03_numeric_distributions")

    if keys:
        presence, diffs = compare_by_keys(df1, df2, keys)
        save_df(presence, "04_row_presence_by_keys")
        save_df(diffs, "05_column_diffs_by_keys")

        print("Сравнение выполнено.")
        print(f"Ключи сопоставления: {keys}")
    else:
        print("Сравнение выполнено.")
        print("Общие ключи не найдены. Выполнено только структурное и статистическое сравнение.")

    print(f"Отчёты сохранены в папку: {OUT_DIR.resolve()}")


if __name__ == "__main__":
    main()