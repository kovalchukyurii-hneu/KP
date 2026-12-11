import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from database import Database
from pages.students import StudentsPage
from pages.subjects import SubjectsPage
from pages.grades import GradesPage
from pages.statistics import StatisticsPage
from pages.about import AboutWindow

PAGES = [
    ("Студенти", StudentsPage, "Список студентів"),
    ("Предмети", SubjectsPage, "Список предметів"),
    ("Оцінки", GradesPage, "Оцінки студентів з предметів"),
    ("Статистика", StatisticsPage, "Середній бал, успішність, діаграма"),
]


class ToolTip:
    """Підказка, яка з'являється при наведенні миші на кнопку."""

    def __init__(self, widget, text):
        """Прив'язує підказку до кнопки."""
        self.__text = text
        self.__window = None
        widget.bind("<Enter>", self.__show)
        widget.bind("<Leave>", self.__hide)

    def __show(self, event):
        """Показує підказку під кнопкою."""
        x, y = event.widget.winfo_rootx(), event.widget.winfo_rooty() + 30
        self.__window = tk.Toplevel(event.widget)
        self.__window.wm_overrideredirect(True)
        self.__window.wm_geometry(f"+{x}+{y}")
        tk.Label(self.__window, text=self.__text, background="#ffffe0",
                 relief="solid", borderwidth=1).pack()

    def __hide(self, _event):
        """Ховає підказку."""
        if self.__window:
            self.__window.destroy()


class App:
    """Головне вікно програми: меню, панель кнопок і область сторінок."""

    def __init__(self, root):
        """Створює головне вікно і відкриває базу даних."""
        self.__root = root
        self.__db = Database()
        self.__page = None
        root.title("Успішність студентів")
        root.geometry("900x650")
        root.resizable(False, False)
        self.__icon = tk.PhotoImage(width=32, height=32)
        self.__icon.put("#2f5d8a", to=(0, 0, 32, 32))
        self.__icon.put("#ffd24a", to=(8, 8, 24, 24))
        root.iconphoto(True, self.__icon)
        self.__create_menu()
        self.__create_toolbar()
        self.__content = ttk.Frame(root)
        self.__content.pack(fill=tk.BOTH, expand=True)
        root.protocol("WM_DELETE_WINDOW", self.__exit)
        if not self.__db.get_students() and messagebox.askyesno(
                "Перший запуск", "База даних порожня. "
                                 "Заповнити тестовими даними?"):
            self.__db.fill_test_data()
        self.__show(StudentsPage)

    def __create_menu(self):
        """Створює панель меню «Файл» і «Довідка»."""
        menu = tk.Menu(self.__root)
        file_menu = tk.Menu(menu, tearoff=0)
        file_menu.add_command(label="Експорт оцінок у CSV",
                              command=self.__export)
        file_menu.add_command(label="Вихід", command=self.__exit)
        menu.add_cascade(label="Файл", menu=file_menu)
        help_menu = tk.Menu(menu, tearoff=0)
        help_menu.add_command(label="Про програму",
                              command=lambda: AboutWindow(self.__root))
        menu.add_cascade(label="Довідка", menu=help_menu)
        self.__root.config(menu=menu)

    def __create_toolbar(self):
        """Створює панель кнопок з підказками."""
        toolbar = ttk.Frame(self.__root, padding=5)
        toolbar.pack(fill=tk.X)
        for name, page, tip in PAGES:
            button = ttk.Button(toolbar, text=name,
                                command=lambda p=page: self.__show(p))
            button.pack(side=tk.LEFT, padx=2)
            ToolTip(button, tip)

    def __show(self, page_class):
        """Показує вибрану сторінку замість поточної."""
        if self.__page:
            self.__page.destroy()
        self.__page = page_class(self.__content, self.__db)
        self.__page.pack(fill=tk.BOTH, expand=True)

    def __export(self):
        """Зберігає всі оцінки у файл CSV."""
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            initialfile="grades.csv")
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file, delimiter=";")
                writer.writerow(["ID", "Студент", "Група", "Предмет", "Бал"])
                writer.writerows(self.__db.get_grades())
        except OSError as error:
            messagebox.showerror("Помилка", f"Файл не збережено:\n{error}")
            return
        messagebox.showinfo("Успіх", "Оцінки збережено у файл.")

    def __exit(self):
        """Закриває базу даних і програму."""
        self.__db.close()
        self.__root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
