REQUIRED_COLUMNS = [
    "pk",
    "X",
    "Y",
    "H",
    "G_n",
    "G_buge"
]


def validate_columns(df):
    """
    Проверяет наличие обязательных столбцов.
    Если хотя бы одного нет — выбрасывает исключение.
    """
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]

    if missing:
        raise ValueError(
            f"Отсутствуют обязательные столбцы: {missing}. "
            f"Программа не может быть запущена."
        )