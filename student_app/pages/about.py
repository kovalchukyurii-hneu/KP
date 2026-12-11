import tkinter as tk
from tkinter import ttk

TEXT = ("Успішність студентів\n\n"
        "Програма для роботи з базою даних\n"
        "про успішність студентів\n\n"
        "Версія: 1.0.0\n"
        "Розробник: Ковальчук Юрій,\n"
        "студент групи 6.04.122.010.24.2\n"
        "ХНЕУ ім. С. Кузнеця, 2026\n"
        "Для зв'язку: kovalchuk.yurii@hneu.net")


class AboutWindow(tk.Toplevel):
    """Модальне вікно з інформацією про програму і розробника."""

    def __init__(self, parent):
        """Показує відомості про програму і чекає, поки вікно закриють."""
        super().__init__(parent)
        self.title("Про програму")
        self.geometry("420x260")
        self.resizable(False, False)
        self.transient(parent)
        ttk.Label(self, text=TEXT, justify=tk.CENTER).pack(pady=15)
        ttk.Button(self, text="OK", command=self.destroy).pack()
        self.grab_set()
        self.wait_window()
