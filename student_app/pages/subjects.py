import sqlite3
from tkinter import ttk, messagebox

from pages.base import TablePage, FormDialog

COLUMNS = ("ID", "Назва предмета", "Тип контролю")
WIDTHS = (50, 500, 200)


class SubjectsPage(TablePage):
    """Сторінка зі списком предметів."""

    def __init__(self, parent, db):
        """Створює сторінку предметів."""
        super().__init__(parent, db, "Предмети", COLUMNS, WIDTHS)

    def load(self):
        """Завантажує предмети з бази даних."""
        self.fill(self._db.get_subjects())

    def add(self):
        """Додає новий предмет."""
        dialog = SubjectDialog(self, "Новий предмет")
        if dialog.result:
            self.__save(self._db.add_subject, *dialog.result)

    def edit(self):
        """Редагує вибраний предмет."""
        subject = self.selected()
        if not subject:
            return
        dialog = SubjectDialog(self, "Редагування предмета", subject[1:])
        if dialog.result:
            self.__save(self._db.update_subject, subject[0], *dialog.result)

    def delete(self):
        """Видаляє вибраний предмет після підтвердження."""
        subject = self.selected()
        if subject and messagebox.askyesno(
                "Підтвердження", f"Видалити предмет «{subject[1]}»?\n"
                                 "Усі оцінки з нього також буде видалено."):
            self._db.delete_subject(subject[0])
            self.load()
            messagebox.showinfo("Успіх", "Предмет видалено.")

    def __save(self, action, *args):
        """Зберігає предмет і повідомляє, якщо така назва вже є."""
        try:
            action(*args)
        except sqlite3.IntegrityError:
            messagebox.showerror("Помилка",
                                 "Предмет з такою назвою вже існує.")
            return
        self.load()
        messagebox.showinfo("Успіх", "Предмет успішно збережено!")


class SubjectDialog(FormDialog):
    """Вікно для введення даних предмета."""

    def __init__(self, parent, title, values=None):
        """Створює поля введення даних предмета."""
        super().__init__(parent, title)
        self.__name = self.add_field("Назва:", ttk.Entry(self, width=40))
        self.__type = self.add_field("Тип контролю:", ttk.Combobox(
            self, values=("Екзамен", "Залік"), state="readonly", width=37))
        if values:
            self.__name.insert(0, values[0])
            self.__type.set(values[1])
        self.show(self.__save)

    def __save(self):
        """Перевіряє введені дані і закриває вікно."""
        name = self.__name.get().strip()
        if not name or not self.__type.get():
            self.error("Заповніть усі поля.")
        else:
            self.result = (name, self.__type.get())
            self.destroy()
