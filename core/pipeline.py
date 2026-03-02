import numpy as np
import logging
from core.spatial_index import build_kdtree, build_neighbors_csr
from core.triad_engine import count_triads, build_triads
from core.exporter import build_compact_dataframe, export_to_csv


def run_pipeline(input_path, output_path, params, progress_callback=None):

    from core.io_excel import load_excel

    logging.info("Загрузка данных")
    if progress_callback:
        progress_callback(10)

    df = load_excel(input_path)

    x = df["X"].to_numpy(dtype=np.float64)
    y = df["Y"].to_numpy(dtype=np.float64)

    logging.info("Построение KDTree")
    tree = build_kdtree(x, y)

    radius = params.get_search_radius()

    if progress_callback:
        progress_callback(30)

    logging.info("Формирование CSR соседей")
    indptr, indices = build_neighbors_csr(tree, x, y, radius)

    if progress_callback:
        progress_callback(50)

    logging.info("Подсчёт триад")
    triad_count = count_triads(
        x, y,
        indptr, indices,
        radius,
        params.kink_max,
        params.asym_max,
        params.require_center_between
    )

    logging.info(f"Найдено триад: {triad_count}")

    if progress_callback:
        progress_callback(70)

    logging.info("Построение массива триад")
    triads = build_triads(
        x, y,
        indptr, indices,
        radius,
        params.kink_max,
        params.asym_max,
        params.require_center_between,
        triad_count
    )

    if progress_callback:
        progress_callback(85)

    logging.info("Формирование DataFrame")
    df_triads = build_compact_dataframe(triads, df)

    logging.info("Экспорт в CSV")
    export_to_csv(df_triads, output_path)

    if progress_callback:
        progress_callback(100)

    logging.info("Готово")

    return triad_count