import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox
)
from database.db_manager import DBManager
from services.csv_exporter import CSVExportService


class StudentPerformanceApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ИС Студенческая успеваемость (БД SQLite + DAL) | ККОТиП")
        self.resize(1000, 600)

        try:
            self.db = DBManager()
        except Exception as e:
            QMessageBox.critical(self, "Критический сбой БД", f"Не удалось инициализировать БД:\n{e}")
            sys.exit(1)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # Панель инструментов
        top_panel = QHBoxLayout()
        self.btn_refresh = QPushButton("🔄 Обновить ведомость")
        self.btn_refresh.clicked.connect(self.load_data)
        top_panel.addWidget(self.btn_refresh)

        self.btn_export = QPushButton("📄 Экспорт в CSV")
        self.btn_export.clicked.connect(self.export_csv)
        top_panel.addWidget(self.btn_export)

        top_panel.addStretch()
        layout.addLayout(top_panel)

        # Таблица
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels([
            "№ зачетки", "ФИО студента", "Группа",
            "Дисциплина", "Оценка", "Форма контроля"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)

        self.load_data()

    def load_data(self):
        try:
            records = self.db.fetch_all_grades()
            self.table.setRowCount(0)
            for row_idx, r in enumerate(records):
                self.table.insertRow(row_idx)
                self.table.setItem(row_idx, 0, QTableWidgetItem(r["record_book_number"]))
                self.table.setItem(row_idx, 1, QTableWidgetItem(r["student_name"]))
                self.table.setItem(row_idx, 2, QTableWidgetItem(r["group_code"]))
                self.table.setItem(row_idx, 3, QTableWidgetItem(r["discipline_name"]))
                self.table.setItem(row_idx, 4, QTableWidgetItem(str(r["grade"])))
                self.table.setItem(row_idx, 5, QTableWidgetItem(r["exam_type"]))
            self.statusBar().showMessage(f"Данные успешно загружены из БД. Всего записей: {len(records)}")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка выполнения запроса", f"Сбой при считывании данных:\n{e}")

    def export_csv(self):
        try:
            records = self.db.fetch_all_grades()
            saved_path = CSVExportService.export_grades_to_csv(records)
            QMessageBox.information(self, "Экспорт завершен", f"Ведомость успешно выгружена в файл: {saved_path}")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка экспорта", f"Не удалось сохранить CSV:\n{e}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = StudentPerformanceApp()
    w.show()
    sys.exit(app.exec())
