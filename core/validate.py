REQUIRED_COLUMNS = [
    "pk",
    "X",
    "Y",
    "H",
    "G_n",
]


OPTIONAL_COLUMNS = [
    "G_buge",
    "PR",
]


def validate_columns(df):
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(
            f"Отсутствуют обязательные столбцы: {missing}. "
            f"Нужны минимум: {REQUIRED_COLUMNS}"
        )