import tkinter as tk
from tkinter import ttk, messagebox


class TablePage(ttk.Frame):
    """Сторінка з таблицею і кнопками Додати, Редагувати, Видалити."""

    def __init__(self, parent, db, title, columns, widths):
        """Створює заголовок, кнопки і таблицю."""
        super().__init__(parent, padding=10)
        self._db = db
        ttk.Label(self, text=title, font=("Arial", 16)).pack(anchor=tk.W)
        buttons = ttk.Frame(self)
        buttons.pack(anchor=tk.W, pady=8)
        for text, command in (("Додати", self.add), ("Редагувати", self.edit),
                              ("Видалити", self.delete)):
            ttk.Button(buttons, text=text,
                       command=command).pack(side=tk.LEFT, padx=(0, 5))
        self._tree = ttk.Treeview(self, columns=columns, show="headings",
                                  height=22)
        for column, width in zip(columns, widths):
            self._tree.heading(column, text=column)
            self._tree.column(column, width=width)
        self._tree.pack(fill=tk.BOTH, expand=True)
        self._tree.bind("<Double-1>", lambda _event: self.edit())
        self.load()

    def fill(self, rows):
        """Заповнює таблицю переданими рядками."""
        self._tree.delete(*self._tree.get_children())
        for row in rows:
            self._tree.insert("", tk.END, values=row)

    def selected(self):
        """Повертає дані вибраного рядка або None."""
        selection = self._tree.selection()
        if not selection:
            messagebox.showwarning("Увага",
                                   "Спочатку виберіть запис у таблиці.")
            return None
        return self._tree.item(selection[0], "values")


class FormDialog(tk.Toplevel):
    """Модальне вікно фіксованого розміру для введення даних."""

    def __init__(self, parent, title):
        """Налаштовує вікно як модальне."""
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.transient(parent)
        self.result = None
        self._row = 0

    def add_field(self, label, widget):
        """Додає підпис і поле введення в наступний рядок вікна."""
        ttk.Label(self, text=label).grid(row=self._row, column=0,
                                         sticky=tk.W, padx=10, pady=5)
        widget.grid(row=self._row, column=1, padx=10, pady=5)
        self._row += 1
        return widget

    def show(self, save):
        """Додає кнопку «Зберегти» і чекає, поки вікно закриють."""
        ttk.Button(self, text="Зберегти", command=save).grid(
            row=self._row, column=0, columnspan=2, pady=10)
        self.grab_set()
        self.wait_window()

    def error(self, text):
        """Показує повідомлення про помилку введення."""
        messagebox.showerror("Помилка", text, parent=self)
