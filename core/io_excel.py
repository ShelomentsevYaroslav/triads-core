import pandas as pd
from core.validate import validate_columns


ALIASES = {
    "pk": "pk",
    "_pk": "pk",

    "x": "X",
    "_x": "X",

    "y": "Y",
    "_y": "Y",

    "h": "H",
    "_h": "H",

    "gn": "G_n",
    "g_n": "G_n",
    "_gn": "G_n",
    "_g_n": "G_n",

    "gbuge": "G_buge",
    "g_buge": "G_buge",
    "_gbuge": "G_buge",
    "_g_buge": "G_buge",

    "pr": "PR",
    "_pr": "PR",
}


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    new_cols = []
    for col in df.columns:
        raw = str(col).strip()
        key = raw.lower()
        new_cols.append(ALIASES.get(key, raw))
    df.columns = new_cols
    return df


def load_excel(path: str) -> pd.DataFrame:
    try:
        if path.lower().endswith(".csv"):
            df = pd.read_csv(path, sep=None, engine="python")
        else:
            df = pd.read_excel(path, engine=None)
    except Exception as e:
        raise RuntimeError(f"Ошибка чтения файла: {e}")

    df = normalize_columns(df)
    validate_columns(df)
    return df