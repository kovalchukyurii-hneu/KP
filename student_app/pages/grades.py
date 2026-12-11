from tkinter import ttk, messagebox

from database import PASS_SCORE
from pages.base import TablePage, FormDialog

COLUMNS = ("ID", "Студент", "Група", "Предмет", "Бал", "Статус")
WIDTHS = (40, 260, 170, 220, 60, 100)


class GradesPage(TablePage):
    """Сторінка зі списком оцінок."""

    def __init__(self, parent, db):
        """Створює сторінку оцінок."""
        super().__init__(parent, db, "Оцінки", COLUMNS, WIDTHS)

    def load(self):
        """Завантажує оцінки і визначає статус «Склав / Не склав»."""
        self.fill([(*g, "Склав" if g[4] >= PASS_SCORE else "Не склав")
                   for g in self._db.get_grades()])

    def __open_dialog(self, title, values=None):
        """Відкриває вікно оцінки зі списками студентів і предметів."""
        students = [f"{s[0]} - {s[1]}" for s in self._db.get_students()]
        subjects = [f"{s[0]} - {s[1]}" for s in self._db.get_subjects()]
        if not students or not subjects:
            messagebox.showwarning("Увага",
                                   "Спочатку додайте студентів і предмети.")
            return None
        return GradeDialog(self, title, students, subjects, values).result

    def add(self):
        """Додає нову оцінку."""
        result = self.__open_dialog("Нова оцінка")
        if result:
            self._db.add_grade(*result)
            self.load()
            messagebox.showinfo("Успіх", "Оцінку успішно додано!")

    def edit(self):
        """Редагує вибрану оцінку."""
        grade = self.selected()
        if not grade:
            return
        result = self.__open_dialog("Редагування оцінки",
                                    self._db.get_grade(grade[0])[1:])
        if result:
            self._db.update_grade(grade[0], *result)
            self.load()
            messagebox.showinfo("Успіх", "Оцінку успішно оновлено!")

    def delete(self):
        """Видаляє вибрану оцінку після підтвердження."""
        grade = self.selected()
        if grade and messagebox.askyesno("Підтвердження",
                                         "Видалити цю оцінку?"):
            self._db.delete_grade(grade[0])
            self.load()
            messagebox.showinfo("Успіх", "Оцінку видалено.")


class GradeDialog(FormDialog):
    """Вікно для введення оцінки."""

    def __init__(self, parent, title, students, subjects, values=None):
        """Створює списки студентів і предметів та поле для бала."""
        super().__init__(parent, title)
        self.__student = self.add_field("Студент:", ttk.Combobox(
            self, values=students, state="readonly", width=37))
        self.__subject = self.add_field("Предмет:", ttk.Combobox(
            self, values=subjects, state="readonly", width=37))
        self.__score = self.add_field("Бал (0–100):",
                                      ttk.Entry(self, width=40))
        if values:
            for box, item_id in ((self.__student, values[0]),
                                 (self.__subject, values[1])):
                for value in box["values"]:
                    if value.startswith(f"{item_id} - "):
                        box.set(value)
            self.__score.insert(0, values[2])
        self.show(self.__save)

    def __save(self):
        """Перевіряє введені дані і закриває вікно."""
        score = self.__score.get().strip()
        if not self.__student.get() or not self.__subject.get() or not score:
            self.error("Заповніть усі поля.")
        elif not score.isdigit() or int(score) > 100:
            self.error("Бал має бути цілим числом від 0 до 100.")
        else:
            self.result = (int(self.__student.get().split(" - ")[0]),
                           int(self.__subject.get().split(" - ")[0]),
                           int(score))
            self.destroy()
