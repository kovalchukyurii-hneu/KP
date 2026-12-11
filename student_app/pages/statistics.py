import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

RANGES = {"0-59": (0, 59), "60-74": (60, 74), "75-89": (75, 89),
          "90-100": (90, 100)}


class StatisticsPage(ttk.Frame):
    """Сторінка з підсумковими показниками і діаграмою розподілу балів."""

    def __init__(self, parent, db):
        """Виводить показники успішності і будує діаграму."""
        super().__init__(parent, padding=10)
        stats = db.get_statistics()
        ttk.Label(self, text="Статистика",
                  font=("Arial", 16)).pack(anchor=tk.W)
        for line in (f"Кількість студентів: {stats['students']}",
                     f"Кількість предметів: {stats['subjects']}",
                     f"Кількість оцінок: {stats['grades']}",
                     f"Середній бал: {stats['average']}",
                     f"Відсоток успішності: {stats['success']} %"):
            ttk.Label(self, text=line, font=("Arial", 12)).pack(anchor=tk.W)
        counts = [len([s for s in stats["scores"] if low <= s <= high])
                  for low, high in RANGES.values()]
        figure = Figure(figsize=(7, 3.8), dpi=100)
        axes = figure.add_subplot()
        axes.bar(list(RANGES), counts, color="#4a7ab5")
        axes.set_title("Розподіл балів")
        axes.set_xlabel("Діапазон балів")
        axes.set_ylabel("Кількість оцінок")
        figure.tight_layout()
        canvas = FigureCanvasTkAgg(figure, master=self)
        canvas.draw()
        canvas.get_tk_widget().pack(pady=10)
