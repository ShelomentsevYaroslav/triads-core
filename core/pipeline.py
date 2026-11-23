import logging
import numpy as np

from core.io_excel import load_excel
from core.spatial_index import build_kdtree, build_neighbors_csr
from core.triad_engine import count_triads, build_triads
from core.exporter import build_compact_dataframe, export_to_csv
from core.statistics import apply_sigma_filter


def _prepare_geometry_xy(df, params):
    """
    Для геометрии триад работаем в метрах.
    coordinate_units: auto | m | km
    """
    x = df["X"].to_numpy(dtype=np.float64)
    y = df["Y"].to_numpy(dtype=np.float64)

    mode = params.normalized_unit_mode()

    if mode == "km":
        logging.info("Единицы координат для геометрии: вручную: км→м")
        return x * 1000.0, y * 1000.0

    if mode == "m":
        logging.info("Единицы координат для геометрии: вручную: м")
        return x, y

    max_abs_x = float(np.nanmax(np.abs(x))) if len(x) else 0.0
    max_abs_y = float(np.nanmax(np.abs(y))) if len(y) else 0.0

    if max(max_abs_x, max_abs_y) < 10000.0:
        logging.info("Единицы координат для геометрии: авто: км→м")
        return x * 1000.0, y * 1000.0

    logging.info("Единицы координат для геометрии: авто: м")
    return x, y


def _to_float64(series):
    return np.asarray(series, dtype=np.float64)


def run_pipeline(input_path, output_path, params, progress_callback=None):
    logging.info("Загрузка данных")
    if progress_callback:
        progress_callback(10)

    df = load_excel(input_path)

    x_geom, y_geom = _prepare_geometry_xy(df, params)
    h = df["H"].to_numpy(dtype=np.float64)

    n_points = len(x_geom)
    logging.info(f"Загружено точек: {n_points}")

    if n_points == 0:
        raise RuntimeError("Входной файл не содержит строк данных.")

    logging.info("Построение KDTree")
    tree = build_kdtree(x_geom, y_geom)

    knn = int(params.knn_neighbors)
    if knn < 4:
        knn = 4

    logging.info("Формирование CSR соседей (kNN)")
    if progress_callback:
        progress_callback(30)

    indptr, indices = build_neighbors_csr(
        tree=tree,
        x=x_geom,
        y=y_geom,
        max_neighbors_per_point=knn
    )

    neigh_counts = indptr[1:] - indptr[:-1]
    total_neighbors = int(len(indices))

    if len(neigh_counts) > 0:
        logging.info(f"Всего соседних связей: {total_neighbors}")
        logging.info(f"Среднее число соседей: {float(neigh_counts.mean()):.2f}")
        logging.info(f"Максимум соседей у точки: {int(neigh_counts.max())}")

    if progress_callback:
        progress_callback(50)

    max_local = int(params.max_local_candidates)
    if max_local < 4:
        max_local = 4

    logging.info("Подсчёт триад")
    triad_count = count_triads(
        x_geom, y_geom, h,
        indptr, indices,
        params.L_value, params.L_op,
        params.kink_value, params.kink_op,
        params.ratio_min, params.ratio_max,
        params.dh_factor, params.dh_op,
        params.require_center_between,
        max_local
    )

    logging.info(f"Найдено триад: {triad_count}")

    if triad_count == 0:
        logging.warning("Триады не найдены. Будет экспортирован пустой файл.")
        empty_df = build_compact_dataframe(
            np.zeros((0, 8), dtype=np.float32),
            df
        )
        export_to_csv(empty_df, output_path)

        stats = {
            "total": 0,
            "valid": 0,
            "removed": 0,
            "removed_percent": 0.0,
            "finite_sigma": 0,
            "invalid_sigma": 0,
        }

        if progress_callback:
            progress_callback(100)

        logging.info("Готово")
        return 0, stats

    if progress_callback:
        progress_callback(70)

    logging.info("Построение массива триад")
    triads = build_triads(
        x_geom, y_geom, h,
        indptr, indices,
        params.L_value, params.L_op,
        params.kink_value, params.kink_op,
        params.ratio_min, params.ratio_max,
        params.dh_factor, params.dh_op,
        params.require_center_between,
        triad_count,
        max_local
    )

    logging.info(f"Массив триад построен: {len(triads)} строк")

    if progress_callback:
        progress_callback(85)

    logging.info("Подготовка DataFrame")
    df_triads = build_compact_dataframe(triads, df)
    logging.info(f"До фильтра: {len(df_triads)} строк")

    finite_sigma = 0
    invalid_sigma = 0

    if "sigma" in df_triads.columns:
        sigma_arr = _to_float64(df_triads["sigma"])
        finite_sigma = int(np.isfinite(sigma_arr).sum())
        invalid_sigma = int(len(sigma_arr) - finite_sigma)
        logging.info(f"Sigma: конечных значений = {finite_sigma}, нечисловых = {invalid_sigma}")
    else:
        logging.warning("Колонка sigma отсутствует — статистическая отбраковка пропущена")

    if "sigma" in df_triads.columns and finite_sigma > 0:
        df_triads, stats = apply_sigma_filter(
            df_triads,
            column="sigma",
            drop=params.drop_rejected
        )
    else:
        stats = {
            "total": len(df_triads),
            "valid": len(df_triads),
            "removed": 0,
            "removed_percent": 0.0,
            "finite_sigma": finite_sigma,
            "invalid_sigma": invalid_sigma if "sigma" in df_triads.columns else len(df_triads),
        }

    logging.info(f"После фильтра: {len(df_triads)} строк")
    logging.info(
        f"Отбраковка: удалено {stats['removed']} из {stats['total']} "
        f"({stats['removed_percent']:.2f}%)"
    )

    if len(df_triads) == 0:
        logging.warning("После фильтра нет данных — экспорт пустого файла")

    logging.info(f"Сохранение в: {output_path}")
    export_to_csv(df_triads, output_path)

    if progress_callback:
        progress_callback(100)

    logging.info("Готово")
    return triad_count, stats