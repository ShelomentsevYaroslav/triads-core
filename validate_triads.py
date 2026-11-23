import pandas as pd
import numpy as np


excel_file = "test.xlsm"
triads_file = "triads_output.csv"


print("Загрузка Excel...")
df = pd.read_excel(excel_file)

print("Загрузка триад...")
triads = pd.read_csv(triads_file, sep=";")


# переводим pk обратно в индексы
center_idx = triads["center_pk"].values.astype(int) - 1
left_idx = triads["left_pk"].values.astype(int) - 1
right_idx = triads["right_pk"].values.astype(int) - 1


print("Проверка индексов...")

n = len(df)

assert (center_idx >= 0).all()
assert (center_idx < n).all()

assert (left_idx >= 0).all()
assert (left_idx < n).all()

assert (right_idx >= 0).all()
assert (right_idx < n).all()

print("OK — индексы корректны")


print("Проверка высот...")

assert np.allclose(
    df["H"].values[center_idx],
    triads["center_H"].values
)

assert np.allclose(
    df["H"].values[left_idx],
    triads["left_H"].values
)

assert np.allclose(
    df["H"].values[right_idx],
    triads["right_H"].values
)

print("OK — высоты совпадают")


print("Проверка расстояний...")

x = df["X"].values
y = df["Y"].values

dx = x[right_idx] - x[left_idx]
dy = y[right_idx] - y[left_idx]

L_check = np.sqrt(dx * dx + dy * dy)

assert np.allclose(L_check, triads["L"].values, atol=1e-4)

print("OK — расстояния L совпадают")


print("Проверка условия ΔH...")

hc = triads["center_H"].values
hl = triads["left_H"].values
hr = triads["right_H"].values

L = triads["L"].values

delta_h = hc - np.minimum(hl, hr)

valid = delta_h > (L / 500)

print("ΔH выполнено для", valid.sum(), "из", len(valid))


print("Проверка центра между крайними...")

xc = x[center_idx]
yc = y[center_idx]

xl = x[left_idx]
yl = y[left_idx]

xr = x[right_idx]
yr = y[right_idx]

dx = xr - xl
dy = yr - yl

denom = dx*dx + dy*dy

t = ((xc-xl)*dx + (yc-yl)*dy) / denom

center_between = (t > 0) & (t < 1)

print("центр между крайними:", center_between.sum(), "из", len(center_between))


print()
print("ВАЛИДАЦИЯ ЗАВЕРШЕНА")
print("Количество триад:", len(triads))