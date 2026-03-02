import numpy as np
import time

from core.config import TriadParams
from core.io_excel import load_excel
from core.spatial_index import build_kdtree, build_neighbors_csr
from core.triad_engine import count_triads, build_triads
from core.exporter import build_compact_dataframe, export_to_csv


def main():

    # ==============================
    # 1. Параметры
    # ==============================
    params = TriadParams()

    # ==============================
    # 2. Загрузка данных
    # ==============================
    print("Загрузка Excel...")
    df = load_excel("test.xlsm")

    x = df["X"].to_numpy(dtype=np.float64)
    y = df["Y"].to_numpy(dtype=np.float64)

    print("Количество точек:", len(x))

    # ==============================
    # 3. Пространственный индекс
    # ==============================
    print("Строим KDTree...")
    tree = build_kdtree(x, y)
    print("KDTree построен")

    radius = params.get_search_radius()
    print("Радиус поиска:", radius)

    print("Строим CSR соседей...")
    t0 = time.time()
    indptr, indices = build_neighbors_csr(tree, x, y, radius)
    print("CSR построен за:", round(time.time() - t0, 3), "сек")

    # ==============================
    # 4. Вычисление триад
    # ==============================
    print("Подсчёт триад...")
    compute_start = time.time()

    Lmax_in_coord_units = radius  # уже переведённые единицы

    triad_count = count_triads(
        x,
        y,
        indptr,
        indices,
        Lmax_in_coord_units,
        params.kink_max,
        params.asym_max,
        params.require_center_between
    )

    print("Количество триад:", triad_count)

    print("Построение массива триад...")
    triads = build_triads(
        x,
        y,
        indptr,
        indices,
        Lmax_in_coord_units,
        params.kink_max,
        params.asym_max,
        params.require_center_between,
        triad_count
    )

    print("Размер массива:", triads.shape)
    print("Время расчёта:", round(time.time() - compute_start, 3), "сек")

    # ==============================
    # 5. Экспорт
    # ==============================
    print("Формируем DataFrame...")
    df_triads = build_compact_dataframe(triads, df)

    print("Экспорт в CSV...")
    export_start = time.time()

    export_to_csv(df_triads, "triads_output")

    print("Время экспорта:", round(time.time() - export_start, 3), "сек")

    print("Готово.")


if __name__ == "__main__":
    main()