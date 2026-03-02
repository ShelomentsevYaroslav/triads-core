from dataclasses import dataclass


@dataclass
class TriadParams:
    """
    Параметры формирования вычислительных триад.
    """

    # --- Геометрические ограничения ---
    Lmax: float = 1000.0        # Максимальная длина триады в МЕТРАХ
    kink_max: float = 0.1       # Максимально допустимый излом S/L
    asym_max: float = 0.5       # min(L1, L2) / max(L1, L2) < asym_max
    require_center_between: bool = True

    # --- Единицы координат ---
    # Если координаты в километрах -> 1000
    # Если координаты в метрах -> 1
    coordinate_unit_scale: float = 1000.0

    # --- Экспорт ---
    excel_safe_limit: int = 900_000

    def get_search_radius(self) -> float:
        """
        Возвращает радиус поиска для KDTree
        с учетом единиц координат.
        """
        return self.Lmax / self.coordinate_unit_scale