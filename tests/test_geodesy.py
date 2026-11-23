import unittest
import math
from core.geodesy import latitude_from_xy, gamma_normal, compute_gamma_geodesy


class TestGeodesy(unittest.TestCase):
    def test_latitude_calculation(self):
        # Проверка пересчета координат Гаусса-Крюгера в широту
        lat = latitude_from_xy(458982.74, 5712713.67)
        self.assertIsNotNone(lat)
        self.assertTrue(50.0 < lat < 60.0)

    def test_gamma_normal(self):
        # Нормальное поле силы тяжести в средних широтах
        gamma = gamma_normal(55.0)
        self.assertTrue(981000.0 < gamma < 982000.0)

    def test_compute_gamma_geodesy(self):
        gamma = compute_gamma_geodesy(458982.74, 5712713.67)
        self.assertIsNotNone(gamma)
        self.assertGreater(gamma, 900000.0)


if __name__ == "__main__":
    unittest.main()
