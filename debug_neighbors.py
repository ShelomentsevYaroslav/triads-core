from core.io_excel import load_excel
from scipy.spatial import cKDTree
import numpy as np

df = load_excel("test.xlsm")

x = df["X"].values
y = df["Y"].values

print("points:", len(x))
print("X range:", x.min(), x.max())
print("Y range:", y.min(), y.max())

tree = cKDTree(np.column_stack((x,y)))

neighbors = tree.query_ball_point([x[0],y[0]], r=1000)

print("neighbors of first point:", len(neighbors))