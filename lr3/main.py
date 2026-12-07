import random
import tkinter as tk
from tkinter import ttk


class MemoryTest:
    def __init__(self, root):
        self.root = root
        root.title("Числовая память")
        root.geometry("560x360")
        root.minsize(420, 300)
        self.timer = None
        menu = tk.Menu(root)
        game = tk.Menu(menu, tearoff=False)
        game.add_command(label="Начать заново", command=self.reset)
        game.add_command(label="Выход", command=root.destroy)
        menu.add_cascade(label="Тест", menu=game)
        sizes = tk.Menu(menu, tearoff=False)
        for size in ("460x320", "560x360", "720x460"):
            sizes.add_command(label=size, command=lambda s=size: root.geometry(s))
        menu.add_cascade(label="Размер окна", menu=sizes)
        root.config(menu=menu)

        panel = ttk.Frame(root, padding=16)
        panel.place(relx=0.5, rely=0.5, anchor="center")
        self.label = ttk.Label(panel)
        self.label.pack()
        self.title = ttk.Label(panel, font=("Segoe UI", 26, "bold"))
        self.title.pack(pady=8)
        self.info = ttk.Label(panel, justify="center", anchor="center", wraplength=355)
        self.info.pack()
        self.entry = ttk.Entry(panel, width=18, justify="center", font=("Segoe UI", 16))
        self.button = ttk.Button(panel)
        self.button.pack(pady=12)
        root.bind("<Return>", self.enter)
        self.reset()

    def enter(self, event):
        if self.state == "answer":
            self.check()
        return "break"

    def reset(self):
        # При перезапуске старый таймер не должен скрыть новое число.
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
        self.length = 3
        self.best = 0
        self.state = "start"
        self.entry.pack_forget()
        self.label.config(text="Тест на запоминание")
        self.title.config(text="Числовая память")
        self.info.config(text="Запомните число за 3 секунды и введите его по памяти. "
                         "Каждый следующий раунд длиннее на одну цифру.")
        self.button.config(text="Начать", command=self.show_number)
        self.button.pack(pady=12)

    def show_number(self):
        self.state = "show"
        self.number = str(random.randint(1, 9)) + "".join(
            str(random.randrange(10)) for _ in range(self.length - 1)
        )
        self.label.config(text=f"Раунд {self.length - 2}")
        self.title.config(text=self.number, wraplength=350)
        self.info.config(text="Запомните число")
        self.entry.pack_forget()
        self.button.pack_forget()
        self.timer = self.root.after(3000, self.ask)

    def ask(self):
        self.timer = None
        self.state = "answer"
        self.title.config(text="Введите число")
        self.info.config(text="Введите цифры в том же порядке.")
        self.entry.delete(0, tk.END)
        self.entry.pack(pady=6)
        self.entry.focus_set()
        self.button.config(text="Проверить", command=self.check)
        self.button.pack(pady=12)

    def check(self):
        answer = self.entry.get().strip()
        if not answer.isascii() or not answer.isdigit():
            self.info.config(text="Введите только цифры от 0 до 9.")
            return
        self.entry.pack_forget()
        if answer == self.number:
            self.best = self.length
            self.length += 1
            self.state = "next"
            self.title.config(text="Верно!")
            self.info.config(text=f"Запомнено цифр: {self.best}")
            self.button.config(text="Следующий раунд", command=self.show_number)
        else:
            self.state = "result"
            self.title.config(text="Результат")
            self.info.config(text=f"Ваш ответ: {answer[:24]}\nПравильное число: {self.number}"
                             f"\nМаксимум верно запомненных цифр: {self.best}")
            self.button.config(text="Ещё раз", command=self.reset)


if __name__ == "__main__":
    window = tk.Tk()
    MemoryTest(window)
    window.mainloop()
