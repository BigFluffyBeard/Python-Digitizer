import tkinter as tk
from tkinter import ttk

import tkinter as tk
from tkinter import ttk
from tkinter import simpledialog

def ask_choice(parent, title, label, options, initial = None):
    result = {"value": None}

    win = tk.Toplevel(parent)
    win.title(title)
    win.transient(parent)
    win.grab_set()   # modal
    win.resizable(False, False)

    ttk.Label(win, text=label).pack(padx=12, pady=(12, 4))

    var = tk.StringVar(value = initial or options[0])
    combo = ttk.Combobox(
        win,
        textvariable=var,
        values=options,
        state="readonly"
    )
    combo.pack(padx=12, pady=6)
    combo.focus_set()

    def ok():
        result["value"] = var.get()
        win.destroy()

    def cancel():
        win.destroy()

    btns = ttk.Frame(win)
    btns.pack(pady=12)

    ttk.Button(btns, text="OK", command=ok).pack(side="left", padx=6)
    ttk.Button(btns, text="Cancel", command=cancel).pack(side="left", padx=6)

    parent.wait_window(win)
    return result["value"]
