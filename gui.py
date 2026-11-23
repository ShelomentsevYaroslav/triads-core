import sys
import logging

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton,
    QFileDialog, QLabel, QMessageBox,
    QProgressBar, QTextEdit, QTabWidget,
    QHBoxLayout, QGroupBox, QFormLayout,
    QDoubleSpinBox, QComboBox, QCheckBox
)
from PySide6.QtCore import QThread, Signal, Qt, QLocale

from core.config import TriadParams
from core.pipeline import run_pipeline

QLocale.setDefault(QLocale(QLocale.C))


class QtLogHandler(logging.Handler):
    def __init__(self, widget):
        super().__init__()
        self.widget = widget

    def emit(self, record):
        msg = self.format(record)
        self.widget.append(msg)


class Worker(QThread):
    progress = Signal(int)
    finished = Signal(int, dict)
    error = Signal(str)

    def __init__(self, input_path, output_path, params):
        super().__init__()
        self.input_path = input_path
        self.output_path = output_path
        self.params = params

    def run(self):
        try:
            count, stats = run_pipeline(
                self.input_path,
                self.output_path,
                self.params,
                progress_callback=self.progress.emit
            )
            self.finished.emit(count, stats)
        except Exception as e:
            self.error.emit(str(e))


class TriadApp(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Triads Core 2.2")
        self.setWindowIcon(QIcon("icon.ico"))
        self.setMinimumWidth(720)

        self.input_path = None
        self.output_path = "triads_output.csv"

        self.init_ui()
        self.apply_style()

    def init_ui(self):
        layout = QVBoxLayout()
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        tab = QWidget()
        tab_layout = QVBoxLayout()
        tab_layout.setContentsMargins(12, 12, 12, 12)
        tab_layout.setSpacing(10)

        # ---------- входной файл ----------
        file_group = QGroupBox("Входной файл")
        file_layout = QVBoxLayout()
        file_layout.setContentsMargins(10, 15, 10, 10)
        file_layout.setSpacing(6)

        self.label_file = QLabel("Файл не выбран")

        btn_select = QPushButton("Выбрать файл")
        btn_select.clicked.connect(self.select_file)

        file_layout.addWidget(self.label_file)
        file_layout.addWidget(btn_select)
        file_group.setLayout(file_layout)
        tab_layout.addWidget(file_group)

        # ---------- параметры ----------
        param_group = QGroupBox("Параметры триад")
        form = QFormLayout()
        form.setContentsMargins(10, 15, 10, 10)
        form.setHorizontalSpacing(10)
        form.setVerticalSpacing(8)
        form.setLabelAlignment(Qt.AlignLeft)
        form.setFormAlignment(Qt.AlignLeft)

        self.l_value = QDoubleSpinBox()
        self.l_value.setDecimals(3)
        self.l_value.setRange(0.001, 1_000_000)
        self.l_value.setSingleStep(10)
        self.l_value.setValue(900.0)

        self.l_operator = QComboBox()
        self.l_operator.addItems(["<", "<=", ">", ">="])
        self.l_operator.setCurrentIndex(1)

        row = QHBoxLayout()
        row.addWidget(self.l_operator)
        row.addWidget(self.l_value)
        form.addRow("Длина триады L", row)

        self.kink_value = QDoubleSpinBox()
        self.kink_value.setDecimals(4)
        self.kink_value.setRange(0.0, 100.0)
        self.kink_value.setSingleStep(0.01)
        self.kink_value.setValue(0.1)

        self.kink_operator = QComboBox()
        self.kink_operator.addItems(["<", "<=", ">", ">="])
        self.kink_operator.setCurrentIndex(1)

        row = QHBoxLayout()
        row.addWidget(self.kink_operator)
        row.addWidget(self.kink_value)
        form.addRow("Излом S/L", row)

        self.ratio_min = QDoubleSpinBox()
        self.ratio_min.setDecimals(4)
        self.ratio_min.setRange(0.0001, 1000.0)
        self.ratio_min.setSingleStep(0.01)
        self.ratio_min.setValue(0.8)

        self.ratio_max = QDoubleSpinBox()
        self.ratio_max.setDecimals(4)
        self.ratio_max.setRange(0.0001, 1000.0)
        self.ratio_max.setSingleStep(0.01)
        self.ratio_max.setValue(1.25)

        row = QHBoxLayout()
        row.addWidget(self.ratio_min)
        row.addWidget(QLabel("≤ L1/L2 ≤"))
        row.addWidget(self.ratio_max)
        form.addRow("Симметрия плеч", row)

        self.dh_factor = QDoubleSpinBox()
        self.dh_factor.setDecimals(2)
        self.dh_factor.setRange(1.0, 1_000_000.0)
        self.dh_factor.setSingleStep(10)
        self.dh_factor.setValue(400.0)

        self.dh_operator = QComboBox()
        self.dh_operator.addItems(["<", "<=", ">", ">="])
        self.dh_operator.setCurrentIndex(2)

        row = QHBoxLayout()
        row.addWidget(QLabel("ΔH"))
        row.addWidget(self.dh_operator)
        row.addWidget(QLabel("L /"))
        row.addWidget(self.dh_factor)
        form.addRow("Превышение", row)

        param_group.setLayout(form)
        tab_layout.addWidget(param_group)

        self.checkbox_drop = QCheckBox("Удалять выбракованные триады")
        self.checkbox_drop.setChecked(False)
        tab_layout.addWidget(self.checkbox_drop)

        # ---------- output ----------
        btn_output = QPushButton("Файл сохранения")
        btn_output.clicked.connect(self.select_output)
        tab_layout.addWidget(btn_output)

        self.label_output = QLabel(self.output_path)
        tab_layout.addWidget(self.label_output)

        # ---------- progress ----------
        self.progress = QProgressBar()
        tab_layout.addWidget(self.progress)

        # ---------- run ----------
        self.btn_run = QPushButton("Запустить расчёт")
        self.btn_run.clicked.connect(self.start_calculation)
        tab_layout.addWidget(self.btn_run)

        tab.setLayout(tab_layout)
        self.tabs.addTab(tab, "Параметры")

        # ---------- logs ----------
        tab_log = QWidget()
        log_layout = QVBoxLayout()

        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)

        log_layout.addWidget(self.log_view)
        tab_log.setLayout(log_layout)

        self.tabs.addTab(tab_log, "Логи")

        self.setLayout(layout)

        handler = QtLogHandler(self.log_view)
        handler.setFormatter(logging.Formatter("%(asctime)s - %(message)s"))

        logger = logging.getLogger()
        logger.handlers.clear()
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)

    def apply_style(self):
        self.setStyleSheet("""
        QWidget { background: #1e1e1e; color: white; }
        QPushButton {
            background: #3a3a3a;
            padding: 8px;
            border-radius: 6px;
        }
        QPushButton:hover {
            background: #505050;
        }
        QProgressBar {
            background: #2b2b2b;
        }
        QProgressBar::chunk {
            background: #4caf50;
        }
        QGroupBox {
            font-weight: bold;
            margin-top: 8px;
        }
        """)

    def select_file(self):
        file, _ = QFileDialog.getOpenFileName(
            self,
            "Выбор входного файла",
            "",
            "Данные (*.xlsx *.xls *.xlsm *.csv);;Excel (*.xlsx *.xls *.xlsm);;CSV (*.csv);;Все файлы (*)"
        )
        if file:
            self.input_path = file
            self.label_file.setText(file)

    def select_output(self):
        file, _ = QFileDialog.getSaveFileName(
            self,
            "Файл сохранения",
            self.output_path,
            "CSV (*.csv);;Все файлы (*)"
        )
        if file:
            self.output_path = file
            self.label_output.setText(file)

    def start_calculation(self):
        if not self.input_path:
            QMessageBox.warning(self, "Ошибка", "Выберите файл")
            return

        if self.ratio_min.value() > self.ratio_max.value():
            QMessageBox.warning(self, "Ошибка", "Неверный диапазон L1/L2")
            return

        params = TriadParams(
            L_value=self.l_value.value(),
            L_op=self.l_operator.currentIndex(),
            kink_value=self.kink_value.value(),
            kink_op=self.kink_operator.currentIndex(),
            ratio_min=self.ratio_min.value(),
            ratio_max=self.ratio_max.value(),
            dh_factor=self.dh_factor.value(),
            dh_op=self.dh_operator.currentIndex(),
            require_center_between=True
        )

        params.drop_rejected = self.checkbox_drop.isChecked()

        self.progress.setValue(0)
        self.btn_run.setEnabled(False)

        self.worker = Worker(
            self.input_path,
            self.output_path,
            params
        )

        self.worker.progress.connect(self.progress.setValue)
        self.worker.finished.connect(self.finished)
        self.worker.error.connect(self.error)
        self.worker.start()

    def finished(self, count, stats):
        self.btn_run.setEnabled(True)

        msg = (
            f"Найдено триад: {count}\n\n"
            f"После отбраковки:\n"
            f"Осталось: {stats['valid']}\n"
            f"Удалено: {stats['removed']}\n"
            f"Доля: {stats['removed_percent']:.2f}%"
        )

        QMessageBox.information(self, "Результат", msg)

    def error(self, msg):
        self.btn_run.setEnabled(True)
        QMessageBox.critical(self, "Ошибка", msg)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TriadApp()
    window.show()
    sys.exit(app.exec())