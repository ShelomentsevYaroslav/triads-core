import math
from typing import Optional

# -----------------------------
# ЭЛЛИПСОИД КРАСОВСКОГО
# -----------------------------
a = 6378245.0
bsb = 6356863.019
aa = 6367558.49587
cc = 16.828067
d = 0.021975
cb = 16036.48027
pi = 3.14159265358979

eskv = ((a ** 2) - (bsb ** 2)) / (bsb ** 2)
ekv = eskv / (1.0 + eskv)

ro = (1.0 / 3600.0) * pi / 180.0
ro = 1.0 / math.tan(ro)


def latitude_from_xy(xx: float, Y: float) -> Optional[float]:
    """
    Точный перевод VBA-макроса Широта(xx, Y).
    На входе:
      xx - X
      Y  - Y
    Если координаты в километрах, переводятся в метры.
    Возвращает широту fi в градусах.
    """
    if Y < 10000:
        xx *= 1000.0
        Y *= 1000.0

    if xx == 0 or Y == 0:
        return None

    nzn = int(xx // 1000000)
    X = xx - (nzn * 1000000) - 500000.0

    BB = 40.0

    # Грубый поиск по градусам
    for _ in range(101):
        bb1 = BB * 3600.0
        bb2 = BB * pi / 180.0

        sdB = math.sin(2.0 * bb2)
        schB = math.sin(4.0 * bb2)
        sshB = math.sin(6.0 * bb2)

        Xb = (aa * bb1 / ro) - (cb * sdB) + (cc * schB) - (d * sshB)

        if Xb < Y:
            BB += 1.0
        else:
            break

    BB -= 1.0

    # Точное уточнение как в VBA
    for _ in range(101):
        bb1 = BB * 3600.0
        bb2 = BB * pi / 180.0

        sdB = math.sin(2.0 * bb2)
        schB = math.sin(4.0 * bb2)
        sshB = math.sin(6.0 * bb2)

        Xb = (aa * bb1 / ro) - (cb * sdB) + (cc * schB - d * sshB)

        diff = Y - Xb
        if abs(diff) < 1.0:
            break

        if abs(diff) > 31.0:
            BB += (diff / 31.0) / 3600.0
        else:
            BB += (diff / 3.1) / 3600.0

    bf = BB
    BB_rad = BB * pi / 180.0

    n0 = a / math.sqrt(1.0 - ekv * (math.sin(BB_rad) ** 2))
    t0 = math.tan(BB_rad)
    np_ = eskv * (math.cos(BB_rad) ** 2)
    v02 = 1.0 + np_

    a2 = (t0 * v02 * ro) / (2.0 * (n0 ** 2))

    ak = 5.0 + 3.0 * (t0 ** 2) + 6.0 * np_ - 6.0 * np_ * (t0 ** 2)
    a4 = (t0 * ro * ak) / (24.0 * (n0 ** 4))

    ak = 61.0 + 90.0 * (t0 ** 2) + 45.0 * (t0 ** 4)
    a6 = (t0 * ro * ak) / (720.0 * (n0 ** 6))

    dbf = -a2 * (X ** 2) + a4 * (X ** 4) - a6 * (X ** 6)

    fi = bf + dbf / 3600.0
    return fi


def gamma_normal(fi_deg: float) -> float:
    fi = math.radians(fi_deg)
    return (
        978030.0
        * (
            1.0
            + 0.005302 * (math.sin(fi) ** 2)
            - 0.000007 * (math.sin(2.0 * fi) ** 2)
        )
        - 14.0
    )


def compute_gamma_geodesy(x: float, y: float) -> Optional[float]:
    fi = latitude_from_xy(x, y)
    if fi is None:
        return None
    return gamma_normal(fi)


# Совместимость со старым кодом
def compute_gamma(x: float, y: float) -> Optional[float]:
    return compute_gamma_geodesy(x, y)