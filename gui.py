import sys
import logging
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton,
    QFileDialog, QLabel, QLineEdit, QMessageBox,
    QProgressBar, QTextEdit, QTabWidget,
    QHBoxLayout, QGroupBox
)
from PySide6.QtCore import QThread, Signal, Qt
from PySide6.QtGui import QFont

from core.config import TriadParams
from core.pipeline import run_pipeline


# ----------------- Логирование -----------------

class QtLogHandler(logging.Handler):
    def __init__(self, widget):
        super().__init__()
        self.widget = widget

    def emit(self, record):
        msg = self.format(record)
        self.widget.append(msg)


# ----------------- Worker Thread -----------------

class Worker(QThread):
    progress = Signal(int)
    finished = Signal(int)
    error = Signal(str)

    def __init__(self, input_path, output_path, params):
        super().__init__()
        self.input_path = input_path
        self.output_path = output_path
        self.params = params

    def run(self):
        try:
            count = run_pipeline(
                self.input_path,
                self.output_path,
                self.params,
                progress_callback=self.progress.emit
            )
            self.finished.emit(count)
        except Exception as e:
            self.error.emit(str(e))


# ----------------- Главное окно -----------------

class TriadApp(QWidget):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Triads Core 2.0")
        self.setWindowIcon(QIcon("icon.ico"))
        self.setMinimumWidth(650)

        self.input_path = None
        self.output_path = "triads_output"

        self.init_ui()
        self.apply_style()

    def init_ui(self):

        main_layout = QVBoxLayout()

        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        # ----------- Вкладка параметров -----------

        self.tab_main = QWidget()
        layout_main = QVBoxLayout()

        # Группа выбора файла
        file_group = QGroupBox("Входные данные")
        file_layout = QVBoxLayout()

        self.label_file = QLabel("Файл не выбран")
        file_layout.addWidget(self.label_file)

        self.btn_select = QPushButton("Выбрать Excel файл")
        self.btn_select.clicked.connect(self.select_file)
        file_layout.addWidget(self.btn_select)

        file_group.setLayout(file_layout)
        layout_main.addWidget(file_group)

        # Параметры
        param_group = QGroupBox("Параметры")
        param_layout = QHBoxLayout()

        self.lmax_input = QLineEdit("1000")
        self.lmax_input.setPlaceholderText("Lmax (метры)")
        param_layout.addWidget(self.lmax_input)

        param_group.setLayout(param_layout)
        layout_main.addWidget(param_group)

        # Папка сохранения
        self.btn_output = QPushButton("Выбрать папку сохранения")
        self.btn_output.clicked.connect(self.select_output)
        layout_main.addWidget(self.btn_output)

        # Прогресс
        self.progress = QProgressBar()
        layout_main.addWidget(self.progress)

        # Кнопка запуска
        self.btn_run = QPushButton("Запустить расчёт")
        self.btn_run.clicked.connect(self.start_calculation)
        layout_main.addWidget(self.btn_run)

        self.tab_main.setLayout(layout_main)
        self.tabs.addTab(self.tab_main, "Параметры")

        # ----------- Вкладка логов -----------

        self.tab_log = QWidget()
        layout_log = QVBoxLayout()

        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        layout_log.addWidget(self.log_view)

        self.tab_log.setLayout(layout_log)
        self.tabs.addTab(self.tab_log, "Логи")

        self.setLayout(main_layout)

        # Настройка логирования
        handler = QtLogHandler(self.log_view)
        handler.setFormatter(logging.Formatter("%(asctime)s - %(message)s"))
        logging.getLogger().addHandler(handler)
        logging.getLogger().setLevel(logging.INFO)

    def apply_style(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #1e1e1e;
                color: #ffffff;
                font-size: 12pt;
            }
            QPushButton {
                background-color: #3a3a3a;
                padding: 8px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #505050;
            }
            QLineEdit {
                background-color: #2b2b2b;
                padding: 6px;
                border-radius: 4px;
            }
            QProgressBar {
                background-color: #2b2b2b;
                border-radius: 4px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #4caf50;
                border-radius: 4px;
            }
        """)

    def select_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите Excel файл",
            "",
            "Excel Files (*.xlsx *.xlsm *.xls)"
        )
        if file_path:
            self.input_path = file_path
            self.label_file.setText(file_path)

    def select_output(self):
        folder = QFileDialog.getExistingDirectory(self, "Выберите папку")
        if folder:
            self.output_path = folder + "/triads_output"
            QMessageBox.information(self, "Папка выбрана", folder)

    def start_calculation(self):
        if not self.input_path:
            QMessageBox.warning(self, "Ошибка", "Выберите файл")
            return

        try:
            lmax = float(self.lmax_input.text())
            params = TriadParams(Lmax=lmax)

            self.btn_run.setEnabled(False)
            self.progress.setValue(0)

            self.worker = Worker(
                self.input_path,
                self.output_path,
                params
            )

            self.worker.progress.connect(self.progress.setValue)
            self.worker.finished.connect(self.calculation_finished)
            self.worker.error.connect(self.calculation_error)

            self.worker.start()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def calculation_finished(self, count):
        self.btn_run.setEnabled(True)
        QMessageBox.information(
            self,
            "Готово",
            f"Найдено триад: {count}"
        )

    def calculation_error(self, message):
        self.btn_run.setEnabled(True)
        QMessageBox.critical(self, "Ошибка", message)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TriadApp()
    window.show()
    sys.exit(app.exec())