import tkinter as tk
from datetime import date, datetime

root = tk.Tk()
root.title("Что мне делать, как мне жить?")
root.configure(bg="black")

title = tk.Label(root, text="Мои текущие задачи", font=("Arial", 20, "bold"), fg="yellow", bg="black")
title.pack(pady=10)

today = date.today()

with open("tasks.txt", "r", encoding="utf-8") as f:
    lines = f.readlines()

for line in lines:
    task, d = line.strip().split("|")
    task_date = datetime.strptime(d, "%Y-%m-%d").date()
    delta = (task_date - today).days

    if delta < 0:
        text = f"Прошло {abs(delta)} дней от {task}"
        color = "red"
    elif delta == 0:
        text = f"Прямо ща происходит {task}"
        color = "yellow"
    else:
        text = f"Осталось {delta} дней до {task}"
        color = "white"

    tk.Label(root, text=text, font=("Arial", 14), fg=color, bg="black").pack(anchor="w")

root.mainloop()
