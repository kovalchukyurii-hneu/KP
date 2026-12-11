from tkinter import ttk, messagebox

from pages.base import TablePage, FormDialog

COLUMNS = ("ID", "ПІБ", "Інститут", "Спеціальність", "Курс", "Група",
           "Сер. бал")
WIDTHS = (40, 220, 100, 170, 50, 160, 70)


class StudentsPage(TablePage):
    """Сторінка зі списком студентів."""

    def __init__(self, parent, db):
        """Створює сторінку студентів."""
        super().__init__(parent, db, "Студенти", COLUMNS, WIDTHS)

    def load(self):
        """Завантажує студентів разом із середнім балом."""
        self.fill([(*s[:6], "—" if s[6] is None else f"{s[6]:.2f}")
                   for s in self._db.get_students()])

    def add(self):
        """Додає нового студента."""
        dialog = StudentDialog(self, "Новий студент")
        if dialog.result:
            self._db.add_student(*dialog.result)
            self.load()
            messagebox.showinfo("Успіх", "Студента успішно додано!")

    def edit(self):
        """Редагує вибраного студента."""
        student = self.selected()
        if not student:
            return
        dialog = StudentDialog(self, "Редагування студента", student[1:6])
        if dialog.result:
            self._db.update_student(student[0], *dialog.result)
            self.load()
            messagebox.showinfo("Успіх", "Дані студента успішно оновлено!")

    def delete(self):
        """Видаляє вибраного студента після підтвердження."""
        student = self.selected()
        if student and messagebox.askyesno(
                "Підтвердження", f"Видалити студента {student[1]}?\n"
                                 "Його оцінки також буде видалено."):
            self._db.delete_student(student[0])
            self.load()
            messagebox.showinfo("Успіх", "Студента видалено.")


class StudentDialog(FormDialog):
    """Вікно для введення даних студента."""

    LABELS = ("ПІБ:", "Інститут:", "Спеціальність:", "Курс (1–4):",
              "Група:")

    def __init__(self, parent, title, values=None):
        """Створює поля введення даних студента."""
        super().__init__(parent, title)
        self.__entries = [self.add_field(label, ttk.Entry(self, width=40))
                          for label in self.LABELS]
        for entry, value in zip(self.__entries, values or []):
            entry.insert(0, value)
        self.show(self.__save)

    def __save(self):
        """Перевіряє введені дані і закриває вікно."""
        values = [entry.get().strip() for entry in self.__entries]
        if not all(values):
            self.error("Заповніть усі поля.")
        elif values[3] not in ("1", "2", "3", "4"):
            self.error("Курс має бути числом від 1 до 4.")
        else:
            values[3] = int(values[3])
            self.result = tuple(values)
            self.destroy()
