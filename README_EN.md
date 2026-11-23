# 🔷 Triads Core

<p align="center">
  <img src="icon.ico" alt="Triads Core Logo" width="96" height="96" />
</p>

<p align="center">
  <strong>High-performance computational engine for geometric search, geodetic analysis, and statistical filtering of gravimetric profile triads</strong>
</p>

<p align="center">
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python Versions"></a>
  <a href="https://numba.pydata.org/"><img src="https://img.shields.io/badge/JIT%20Core-Numba%20LLVM-00A3E0?style=for-the-badge&logo=numba&logoColor=white" alt="Numba"></a>
  <a href="https://doc.qt.io/qtforpython-6/"><img src="https://img.shields.io/badge/GUI-PySide6%20%2F%20Qt6-41CD52?style=for-the-badge&logo=qt&logoColor=white" alt="PySide6"></a>
  <a href="https://scipy.org/"><img src="https://img.shields.io/badge/Spatial-SciPy%20cKDTree-8CAAE6?style=for-the-badge&logo=scipy&logoColor=white" alt="SciPy"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-F7DF1E?style=for-the-badge&logoColor=black" alt="License: MIT"></a>
</p>

<p align="center">
  <b><a href="README.md">🇷🇺 Русский</a></b> | <b><a href="README_EN.md">🇬🇧 English</a></b>
</p>

---

## 📋 Table of Contents

- [About the Project](#-about-the-project)
- [Performance Benchmark](#-performance-benchmark)
- [Mathematical Model of Triads](#-mathematical-model-of-triads)
- [Architecture & Pipeline](#-architecture--pipeline)
- [Key Features](#-key-features)
- [Graphical User Interface (GUI)](#-graphical-user-interface-gui)
- [Command-Line Interface (CLI)](#-command-line-interface-cli)
- [Python API](#-python-api)
- [Data Formats](#-data-formats)
- [Quick Start](#-quick-start)
- [Building Standalone Executable (.exe)](#-building-standalone-executable-exe)
- [Project Structure](#-project-structure)
- [Testing](#-testing)
- [License and Author](#-license-and-author)

---

## 🎯 About the Project

**Triads Core** is a specialized geodetic and geophysical computing platform engineered for high-throughput searching, analysis, and statistical validation of triplet points (**triads**) along extensive surveying routes.

Originally created to supersede outdated Excel VBA macros prone to combinatorial explosion ($O(N^3)$), memory exhaust, and application freezes when analyzing field surveys with tens of thousands of points.

**Core architectural pillars:**
1. **Spatial Indexing with `scipy.spatial.cKDTree`** combined with kNN-bounded neighborhood matrices in **Compressed Sparse Row (CSR)** format, eradicating combinatorial bottlenecks.
2. **Numba JIT Engine**: Direct contiguous flat memory buffer processing compiled to native machine instructions via LLVM.
3. **Geodesy Engine**: Krasovsky 1940 ellipsoid (SK-42 / Gauss-Kruger) forward transformation into geodetic latitude and Helmert normal gravity field $\gamma$.
4. **Physical Density Estimation**: Calculation of elevations and anomaly gradients $\Delta H, \Delta G_n, \Delta G_{\text{Bouguer}}, \Delta PR, \Delta \gamma$ and intermediate layer density $\sigma$.
5. **Iterative Outlier Filtering**: $3\sigma$ standard deviation iterative outlier rejection.
6. **Modern Dark-Themed GUI (PySide6 / Qt6)**: Non-blocking asynchronous `QThread` execution, real-time logging terminal, and interactive parameters.

---

## ⚡ Performance Benchmark

Benchmarked against an authentic surveying dataset of **27,348 geodetic stations** with search baseline radius $L \le 900$ m (yielded **91,158 validated triads**, **273,474 output rows**):

| Criterion | Legacy Excel VBA Macro | Triads Core (Numba + CSR) | Speedup / Benefit |
| :--- | :---: | :---: | :---: |
| **Execution Time** | ~40–50 minutes | **~18 seconds** | 🚀 **>150x Faster** |
| **Complexity** | $O(N^3)$ naive loop | $O(N \log N + N \cdot k^2)$ | 📉 No crashes |
| **RAM Footprint** | Excel 32/64-bit exhaustion | ~300 MB | 🛡️ Rock-solid stability |
| **Responsiveness** | "Excel is not responding" | Async UI + live progress | ✨ Smooth UX |
| **Outlier Rejection** | Manual / Semi-automated | Automated iterative $3\sigma$ | 🎯 Scientific precision |

---

## 📐 Mathematical Model of Triads

### 1. Triad Geometry

A triad is composed of three points:
- $P_j (X_j, Y_j, H_j)$ — left (start) vertex;
- $P_i (X_i, Y_i, H_i)$ — central vertex;
- $P_k (X_k, Y_k, H_k)$ — right (end) vertex.

```
       P_j (left)
         \
          \  L1
           \
            *------------ P_i (center)
           /      S      /
          /             /
         /  L2         /
        /             /
       P_k (right)   * (projection of P_i onto chord)
       |<----------------- L ----------------->|
```

- **Baseline ($L$)**:
  $$L = \sqrt{(X_k - X_j)^2 + (Y_k - Y_j)^2}, \quad L \le L_{max}$$

- **Arm lengths ($L_1, L_2$)**:
  $$L_1 = \sqrt{(X_i - X_j)^2 + (Y_i - Y_j)^2}, \quad L_2 = \sqrt{(X_i - X_k)^2 + (Y_i - Y_k)^2}$$

- **Arm asymmetry ratio**:
  $$ratio = \frac{L_1}{L_2}, \quad ratio_{min} \le ratio \le ratio_{max} \quad (\text{typically } 0.8 \dots 1.25)$$

- **Central vertex betweenness criterion**:
  $$t = \frac{(X_i - X_j)(X_k - X_j) + (Y_i - Y_j)(Y_k - Y_j)}{L^2}, \quad 0 < t < 1$$

- **Curvature / Kink ratio ($S/L$)**:
  $$S = \frac{|(X_k - X_j)(Y_j - Y_i) - (X_j - X_i)(Y_k - Y_j)|}{L}, \quad \frac{S}{L} \le kink_{max} \quad (\text{typically } \le 0.1)$$

- **Elevation difference ($\Delta H$)**:
  Linearly interpolated elevation on the chord:
  $$H_{interp} = H_j + (H_k - H_j) \cdot \frac{L_1}{L_1 + L_2}$$
  $$|\Delta H| = |H_i - H_{interp}| > \frac{L}{dh\_factor} \quad (\text{default } dh\_factor = 400)$$

---

### 2. Geodesy & Gravimetry

- **Latitude ($\varphi$) on Krasovsky 1940 Ellipsoid**:
  Using semi-major axis $a = 6\,378\,245.0$ m and polar flattening constants, Gauss-Kruger planar coordinates $(X, Y)$ are converted to geodetic latitude $\varphi$.

- **Helmert Normal Gravity Field ($\gamma_0$)**:
  $$\gamma_0(\varphi) = 978\,030.0 \cdot \left(1 + 0.005302 \cdot \sin^2 \varphi - 0.000007 \cdot \sin^2 2\varphi\right) - 14.0 \quad \text{mGal}$$

- **Parameter Increments ($\Delta V$)**:
  For each measurement $V \in \{G_n, G_{\text{Bouguer}}, PR, \gamma\}$:
  $$\Delta V = V_i - \left[ V_j + (V_k - V_j) \cdot \frac{L_1}{L_1 + L_2} \right]$$

- **Intermediate Layer Density ($\sigma$)**:
  $$\sigma = \frac{0.3086 \cdot \Delta H + (\Delta G_n - \Delta \gamma)}{0.0419 \cdot \Delta H}$$

---

### 3. Iterative $3\sigma$ Outlier Filter

1. Computes sample mean $\bar{\sigma}$ and standard deviation $s$.
2. Identifies anomalous elements exceeding:
   $$|\sigma - \bar{\sigma}| > 3s$$
3. Re-evaluates statistics iteratively up to 10 passes until convergence.
4. When `drop_rejected=True`, filtered anomalies are excluded from the output dataset.

---

## 🏗 Architecture & Pipeline

```mermaid
flowchart TD
    A["📂 Input Survey Dataset\n(.xlsx, .xlsm, .csv)"] --> B["core.io_excel & core.validate\nHeader normalization & validation"]
    B --> C["core.spatial_index\nSciPy cKDTree Construction"]
    C --> D["core.spatial_index\nkNN Compressed Sparse Row (CSR) Graph"]
    D --> E["core.triad_engine (Numba JIT)\nHigh-speed triplet search & filter"]
    E --> F["core.geodesy\nKrasovsky 1940: (X, Y) → φ → γ"]
    F --> G["core.exporter\nIncrements ΔH, ΔG, Δγ & density σ"]
    G --> H["core.statistics\nIterative 3-sigma rejection"]
    H --> I["💾 Output Export\n(Compact long-format CSV / Excel)"]
```

---

## 🚀 Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/ShelomentsevYaroslav/triads-core.git
cd triads-core
```

### 2. Set up virtual environment
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the application
```bash
# Graphical User Interface
python gui.py

# Command-line interface
python main.py
```

---

## 🖥 Graphical User Interface (GUI)

Launch the GUI:
```bash
python gui.py
```
- Sleek Qt dark theme with styled widgets.
- File dialogs for `.xlsx`, `.xlsm`, `.xls`, `.csv`.
- Real-time logging pane and worker progress tracking.
- Interactive operator selector ($<, \le, >, \ge$) for thresholds.

---

## 💻 Command-Line Interface (CLI)

```bash
# Default execution (reads test.xlsm, writes triads_output.csv)
python main.py

# Custom input and output targets
python main.py survey.xlsx -o result.csv

# Fine-tuned threshold constraints
python main.py data.csv -o output.csv --l-val 1000 --kink 0.08 --ratio-min 0.75 --ratio-max 1.33 --drop-rejected

# View CLI options
python main.py --help
```

---

## 🐍 Python API

```python
from core.config import TriadParams
from core.pipeline import run_pipeline

params = TriadParams(
    L_value=900.0,
    L_op=1,                 # <= 900 m
    kink_value=0.1,         # S/L <= 0.1
    ratio_min=0.8,
    ratio_max=1.25,
    dh_factor=400.0,
    coordinate_units="auto",
    drop_rejected=True
)

triad_count, stats = run_pipeline(
    input_path="survey_data.xlsx",
    output_path="triads_result.csv",
    params=params
)
print(f"Processed {triad_count} triads successfully.")
```

---

## 📦 Building Standalone Executable (.exe)

Package the standalone Windows application using [PyInstaller](https://pyinstaller.org/):

```bash
pyinstaller TriadsCore.spec
```

The resulting executable `TriadsCore.exe` will be located in the `dist/` directory.

---

## 🧪 Testing

Execute the test suite with pytest:

```bash
pip install -r requirements-dev.txt
pytest -v
```

Or using the standard library:

```bash
python -m unittest discover -s tests -p "test_*.py"
```

---

## 📄 License & Author

Distributed under the **MIT License**. See [LICENSE](LICENSE) for details.

- **Author**: Yaroslav Shelomentsev ([@ShelomentsevYaroslav](https://github.com/ShelomentsevYaroslav))
- **Repository**: [https://github.com/ShelomentsevYaroslav/triads-core](https://github.com/ShelomentsevYaroslav/triads-core)
