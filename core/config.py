from dataclasses import dataclass


@dataclass
class TriadParams:
    # Геометрические ограничения триады
    L_value: float = 900.0
    L_op: int = 1          # 0:< 1:<= 2:> 3:>=

    kink_value: float = 0.1
    kink_op: int = 1       # обычно <=

    ratio_min: float = 0.8
    ratio_max: float = 1.25

    # Превышение центральной точки
    dh_factor: float = 400.0
    dh_op: int = 2         # обычно >

    require_center_between: bool = True

    # Поиск соседей
    knn_neighbors: int = 16
    max_local_candidates: int = 16

    # Единицы координат: auto | m | km
    coordinate_units: str = "auto"

    # Статистическая очистка
    drop_rejected: bool = False
    sigma_max_iter: int = 10

    # Безопасность
    max_triads: int = 2_000_000

    def normalized_unit_mode(self) -> str:
        mode = str(self.coordinate_units).strip().lower()
        if mode not in {"auto", "m", "km"}:
            return "auto"
        return mode
