import unittest
import numpy as np
import pandas as pd
from core.config import TriadParams
from core.spatial_index import build_kdtree, build_neighbors_csr
from core.triad_engine import count_triads, build_triads
from core.pipeline import run_pipeline


class TestTriadEngine(unittest.TestCase):
    def setUp(self):
        # 5 коллинеарных точек вдоль оси X
        self.x = np.array([0.0, 200.0, 400.0, 600.0, 800.0], dtype=np.float64)
        self.y = np.array([0.0, 0.0, 0.0, 0.0, 0.0], dtype=np.float64)
        self.h = np.array([10.0, 15.0, 10.0, 16.0, 10.0], dtype=np.float64)

    def test_kdtree_and_csr(self):
        tree = build_kdtree(self.x, self.y)
        indptr, indices = build_neighbors_csr(tree, self.x, self.y, max_neighbors_per_point=4)
        self.assertEqual(len(indptr), len(self.x) + 1)
        self.assertEqual(len(indices), len(self.x) * 4)

    def test_pipeline_execution(self):
        # Тест на примере из examples
        params = TriadParams(
            L_value=1200.0,
            L_op=1,
            kink_value=0.2,
            kink_op=1,
            ratio_min=0.5,
            ratio_max=2.0,
            dh_factor=200.0,
            dh_op=2,
            require_center_between=True
        )
        count, stats = run_pipeline(
            input_path="examples/sample_points.csv",
            output_path="examples/sample_output.csv",
            params=params
        )
        self.assertIsInstance(count, int)
        self.assertIn("valid", stats)


if __name__ == "__main__":
    unittest.main()
