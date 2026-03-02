import pandas as pd
from core.validate import validate_columns


def load_excel(path: str) -> pd.DataFrame:
    """
    Загружает Excel-файл и проверяет обязательные столбцы.
    Поддерживает xlsx, xls, xlsm.
    """

    try:
        df = pd.read_excel(path, engine=None)
    except Exception as e:
        raise RuntimeError(f"Ошибка чтения файла: {e}")

    # Убираем лишние пробелы в названиях столбцов
    df.columns = [str(col).strip() for col in df.columns]

    # Проверяем обязательные столбцы
    validate_columns(df)

    return df