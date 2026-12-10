import sqlite3
from typing import List, Dict, Any

class DBManager:
    def __init__(self, db_path: str = "student_performance.db"):
        self.db_path = db_path
        self.init_database()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_database(self):
        """Создание таблиц и начальное наполнение тестовыми данными"""
        with self._get_connection() as conn:
            cur = conn.cursor()
            
            cur.execute("""
                CREATE TABLE IF NOT EXISTS study_groups (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    group_code TEXT NOT NULL UNIQUE,
                    specialty TEXT NOT NULL
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS disciplines (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    discipline_name TEXT NOT NULL UNIQUE,
                    teacher_name TEXT NOT NULL
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS student_grades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    record_book_number TEXT NOT NULL UNIQUE,
                    student_name TEXT NOT NULL,
                    group_id INTEGER NOT NULL REFERENCES study_groups(id) ON DELETE RESTRICT,
                    discipline_id INTEGER NOT NULL REFERENCES disciplines(id) ON DELETE RESTRICT,
                    grade INTEGER NOT NULL DEFAULT 5,
                    exam_type TEXT NOT NULL DEFAULT 'Экзамен'
                );
            """)

            cur.execute("SELECT COUNT(*) FROM study_groups;")
            if cur.fetchone()[0] == 0:
                cur.executemany(
                    "INSERT INTO study_groups (group_code, specialty) VALUES (?, ?);",
                    [
                        ("ИС-21", "09.02.12 Техническая эксплуатация ИС"),
                        ("ИС-22", "09.02.12 Техническая эксплуатация ИС"),
                        ("ПРО-21", "09.02.07 Информационные системы и программирование"),
                        ("СА-21", "09.02.06 Сетевое и системное администрирование"),
                        ("ИБ-21", "10.02.05 Обеспечение информационной безопасности")
                    ]
                )
                cur.executemany(
                    "INSERT INTO disciplines (discipline_name, teacher_name) VALUES (?, ?);",
                    [
                        ("Разработка информационных систем", "Смирнов А.В."),
                        ("Базы данных и СУБД", "Козлова Е.Н."),
                        ("Операционные системы и среды", "Морозов И.П."),
                        ("Компьютерные сети", "Волков Д.С."),
                        ("Основы алгоритмизации", "Лебедева О.М.")
                    ]
                )
                cur.executemany(
                    """INSERT INTO student_grades (record_book_number, student_name, group_id, discipline_id, grade, exam_type) 
                       VALUES (?, ?, ?, ?, ?, ?);""",
                    [
                        ("ЗК-2026-01", "Александров Максим Денисович", 1, 1, 5, "Экзамен"),
                        ("ЗК-2026-02", "Белова Дарья Сергеевна", 1, 2, 4, "Диф. зачет"),
                        ("ЗК-2026-03", "Громов Артем Ильич", 3, 5, 5, "Экзамен"),
                        ("ЗК-2026-04", "Дмитриева Анна Павловна", 2, 1, 4, "Экзамен"),
                        ("ЗК-2026-05", "Егоров Кирилл Андреевич", 4, 4, 3, "Диф. зачет")
                    ]
                )
            conn.commit()

    def fetch_all_grades(self) -> List[Dict[str, Any]]:
        """Выборка ведомости успеваемости с объединением справочников (JOIN)"""
        query = """
            SELECT 
                sg.id,
                sg.record_book_number,
                sg.student_name,
                g.group_code,
                d.discipline_name,
                sg.grade,
                sg.exam_type
            FROM student_grades sg
            JOIN study_groups g ON sg.group_id = g.id
            JOIN disciplines d ON sg.discipline_id = d.id
            ORDER BY sg.id ASC;
        """
        with self._get_connection() as conn:
            cur = conn.cursor()
            cur.execute(query)
            return [dict(row) for row in cur.fetchall()]
