import sqlite3

DB_NAME = "students.db"
PASS_SCORE = 60


class Database:
    """Робота з базою даних про успішність студентів."""

    def __init__(self, db_name=DB_NAME):
        """Відкриває файл бази даних і створює таблиці, якщо їх немає."""
        self.__conn = sqlite3.connect(db_name)
        self.__conn.execute("PRAGMA foreign_keys = ON")
        self.__conn.executescript("""
            CREATE TABLE IF NOT EXISTS Students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                institute TEXT NOT NULL,
                specialty TEXT NOT NULL,
                course INTEGER NOT NULL,
                group_name TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS Subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                control_type TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS Grades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL
                    REFERENCES Students(id) ON DELETE CASCADE,
                subject_id INTEGER NOT NULL
                    REFERENCES Subjects(id) ON DELETE CASCADE,
                score INTEGER NOT NULL);
        """)

    def __execute(self, query, params=()):
        """Виконує запит на зміну даних і зберігає зміни."""
        with self.__conn:
            self.__conn.execute(query, params)

    def __select(self, query, params=()):
        """Виконує запит на читання і повертає список рядків."""
        return self.__conn.execute(query, params).fetchall()

    def get_students(self):
        """Повертає список студентів разом із середнім балом кожного."""
        return self.__select("""
            SELECT st.*, ROUND(AVG(g.score), 2) FROM Students st
            LEFT JOIN Grades g ON g.student_id = st.id
            GROUP BY st.id ORDER BY st.group_name, st.full_name""")

    def add_student(self, *values):
        """Додає студента: ПІБ, інститут, спеціальність, курс, група."""
        self.__execute("INSERT INTO Students (full_name, institute, specialty,"
                       " course, group_name) VALUES (?, ?, ?, ?, ?)", values)

    def update_student(self, student_id, *values):
        """Оновлює дані студента."""
        self.__execute("UPDATE Students SET full_name = ?, institute = ?, "
                       "specialty = ?, course = ?, group_name = ? "
                       "WHERE id = ?", (*values, student_id))

    def delete_student(self, student_id):
        """Видаляє студента разом з його оцінками."""
        self.__execute("DELETE FROM Students WHERE id = ?", (student_id,))

    def get_subjects(self):
        """Повертає предмети: id, назва, тип контролю."""
        return self.__select("SELECT * FROM Subjects ORDER BY name")

    def add_subject(self, *values):
        """Додає предмет: назва, тип контролю."""
        self.__execute("INSERT INTO Subjects (name, control_type) "
                       "VALUES (?, ?)", values)

    def update_subject(self, subject_id, *values):
        """Оновлює предмет."""
        self.__execute("UPDATE Subjects SET name = ?, control_type = ? "
                       "WHERE id = ?", (*values, subject_id))

    def delete_subject(self, subject_id):
        """Видаляє предмет разом з оцінками з нього."""
        self.__execute("DELETE FROM Subjects WHERE id = ?", (subject_id,))

    def get_grades(self):
        """Повертає оцінки: id, студент, група, предмет, бал."""
        return self.__select("""
            SELECT g.id, st.full_name, st.group_name, sb.name, g.score
            FROM Grades g
            JOIN Students st ON g.student_id = st.id
            JOIN Subjects sb ON g.subject_id = sb.id
            ORDER BY st.full_name, sb.name""")

    def get_grade(self, grade_id):
        """Повертає одну оцінку: id, student_id, subject_id, бал."""
        return self.__select("SELECT * FROM Grades WHERE id = ?",
                             (grade_id,))[0]

    def add_grade(self, *values):
        """Додає оцінку: student_id, subject_id, бал."""
        self.__execute("INSERT INTO Grades (student_id, subject_id, score) "
                       "VALUES (?, ?, ?)", values)

    def update_grade(self, grade_id, *values):
        """Оновлює оцінку."""
        self.__execute("UPDATE Grades SET student_id = ?, subject_id = ?, "
                       "score = ? WHERE id = ?", (*values, grade_id))

    def delete_grade(self, grade_id):
        """Видаляє оцінку."""
        self.__execute("DELETE FROM Grades WHERE id = ?", (grade_id,))

    def get_statistics(self):
        """Рахує кількість записів, середній бал і відсоток успішності."""
        scores = [row[0] for row in self.__select("SELECT score FROM Grades")]
        count = len(scores) or 1
        return {
            "students": len(self.get_students()),
            "subjects": len(self.get_subjects()),
            "grades": len(scores),
            "average": round(sum(scores) / count, 2),
            "success": round(len([s for s in scores if s >= PASS_SCORE])
                             / count * 100, 2),
            "scores": scores,
        }

    def fill_test_data(self):
        """Заповнює порожню базу тестовими даними."""
        if self.get_students():
            return
        names = ["Іваненко Олег Петрович", "Петренко Анна Сергіївна",
                 "Сидоренко Максим Ігорович", "Коваленко Ірина Олегівна",
                 "Шевченко Дмитро Андрійович"]
        for i, name in enumerate(names):
            group = "6.04.122.010.24.1" if i < 2 else "6.04.122.010.24.2"
            self.add_student(name, "ННІ ІТ", "Комп'ютерні науки", 3, group)
        for subject in (("Програмування", "Екзамен"),
                        ("Бази даних", "Екзамен"),
                        ("Англійська мова", "Залік")):
            self.add_subject(*subject)
        scores = [(85, 92, 74), (58, 66, 81), (95, 88, 70), (71, 45, 63),
                  (62, 79, 90)]
        for student_id, row in enumerate(scores, start=1):
            for subject_id, score in enumerate(row, start=1):
                self.add_grade(student_id, subject_id, score)

    def close(self):
        """Закриває з'єднання з базою даних."""
        self.__conn.close()
