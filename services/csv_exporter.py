import csv
from typing import List, Dict, Any

class CSVExportService:
    """Служебный модуль для экспорта ведомости успеваемости в формат CSV"""

    @staticmethod
    def export_grades_to_csv(records: List[Dict[str, Any]], file_path: str = "grades_export.csv") -> str:
        headers = [
            "ID", "Номер зачетки", "ФИО студента",
            "Группа", "Дисциплина", "Оценка", "Форма контроля"
        ]
        with open(file_path, mode="w", encoding="utf-8-sig", newline="") as file:
            writer = csv.writer(file, delimiter=";")
            writer.writerow(headers)
            for r in records:
                writer.writerow([
                    r["id"],
                    r["record_book_number"],
                    r["student_name"],
                    r["group_code"],
                    r["discipline_name"],
                    r["grade"],
                    r["exam_type"]
                ])
        return file_path
