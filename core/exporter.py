import pandas as pd
import numpy as np


def build_compact_dataframe(triads, df_source):
    """
    Компактный аналитический формат.
    """

    center_idx = triads[:, 0].astype(np.int32)
    left_idx = triads[:, 1].astype(np.int32)
    right_idx = triads[:, 2].astype(np.int32)

    result = pd.DataFrame({
        "center_pk": df_source["pk"].values[center_idx],
        "left_pk": df_source["pk"].values[left_idx],
        "right_pk": df_source["pk"].values[right_idx],
        "L": triads[:, 5],
        "S_over_L": triads[:, 6],
        "asym_ratio": triads[:, 7],
    })

    # аккуратное округление
    result["L"] = result["L"].round(6)
    result["S_over_L"] = result["S_over_L"].round(6)
    result["asym_ratio"] = result["asym_ratio"].round(6)

    return result


def export_to_csv(df, filename):
    """
    Быстрый экспорт в CSV с разделителем ';'
    (корректно открывается в русской версии Excel)
    """
    full_name = f"{filename}.csv"
    df.to_csv(full_name, index=False, sep=";", encoding="utf-8-sig")
    print(f"Сохранено: {full_name}")