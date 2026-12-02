"""Simple window app for the TODO list (uses the same functions as todo.py).

Run: python3 gui.py
"""
import os
import tkinter as tk
from tkinter import messagebox

import todo

conn = todo.connect(os.environ.get("TODO_DB", "todo.db"))


def refresh():
    listbox.delete(0, tk.END)
    for t in todo.list_tasks(conn):
        mark = "[x]" if t["done"] else "[ ]"
        listbox.insert(tk.END, f"{t['id']}. {mark} {t['title']}")


def selected_id():
    sel = listbox.curselection()
    if not sel:
        messagebox.showinfo("TODO", "Select a task first")
        return None
    return int(listbox.get(sel[0]).split(".")[0])


def add():
    try:
        todo.add_task(conn, entry.get())
    except ValueError as e:
        messagebox.showerror("TODO", str(e))
        return
    entry.delete(0, tk.END)
    refresh()


def done():
    task_id = selected_id()
    if task_id is not None:
        todo.mark_done(conn, task_id)
        refresh()


def delete():
    task_id = selected_id()
    if task_id is not None:
        todo.delete_task(conn, task_id)
        refresh()


root = tk.Tk()
root.title("My TODO list")

entry = tk.Entry(root, width=40)
entry.pack(padx=10, pady=5)
entry.bind("<Return>", lambda e: add())

tk.Button(root, text="Add", command=add).pack()

listbox = tk.Listbox(root, width=50, height=12)
listbox.pack(padx=10, pady=5)

tk.Button(root, text="Mark done", command=done).pack(side=tk.LEFT, padx=10, pady=10)
tk.Button(root, text="Delete", command=delete).pack(side=tk.RIGHT, padx=10, pady=10)

refresh()
root.mainloop()
