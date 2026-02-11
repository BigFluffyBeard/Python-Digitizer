import tkinter as tk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plot
import matplotlib
from CopyFPD import FPDState, load_image, choose_scales, choose_coordinates, calibrate_axes, Affines, digitize, exporteru

matplotlib.use("TkAgg")

# root = Tk()

# Loading state methods
#def load_image(self):
#    load_image(self.state)

#def calibrate_axes(self):
#    calibrate_axes(self.state)

#def digitize(self):
#    digitize(self.state)

#def exporteru(self):
#    exporteru(self.state)

class UI(tk.Tk):
    def __init__(self):
        super().__init__()

        # self.image = None
        # self.Xp = None
        # self.Yp = None
        # self.X = None
        # self.Y = None

        # Window setup
        self.title("FreePlotDigitizer — $Free.99 Edition")
        self.geometry("1000x700")
        self.minsize(800, 600)

        # Figure
        # self.fig, self.ax = plot.subplots()
        # self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        # self.canvas.get_tk_widget().pack(fill = "both", expand=True)

        # self.state = FPDState(ax = self.ax, fig = self.fig, root = self)

        self._build_menu()
        self._build_layout()
        self._build_status_bar()

    # ------------------------
    # Menu bar
    # ------------------------
    def _build_menu(self):
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Open Image")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.quit)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About")

        menubar.add_cascade(label="File", menu=file_menu)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.config(menu=menubar)

    # ------------------------
    # Main layout
    # ------------------------
    def _build_layout(self):
        # Root container
        self.mainframe = ttk.Frame(self, padding=5)
        self.mainframe.pack(fill="both", expand=True)

        self.mainframe.columnconfigure(0, weight = 0)
        self.mainframe.columnconfigure(1, weight = 1)
        self.mainframe.rowconfigure(0, weight = 1)

        # Left panel (controls)
        self.control_panel = ttk.Frame(self.mainframe, width=220)
        self.control_panel.grid(row = 0, column = 0, sticky = "ns")
        self.control_panel.grid_propagate(False)

        self.control_panel.columnconfigure(0, weight = 1)

       # ttk.Label(
       #     self.control_panel,
       #     text="Controls",
       #     font=("Segoe UI", 11, "bold")
       # ).pack(anchor="w", pady=(0, 10))

        # Buttons, man!
        buttons = [
            ("Load Image", lambda: load_image(self.state)),
            ("Choose Scales", lambda: choose_scales(self.state)),
            ("Choose coordinates", lambda: choose_coordinates(self.state)),
            ("Calibrate Axes", lambda: calibrate_axes(self.state)),
            ("Graph Type", lambda: Affines(self.state)),
            ("Digitize", lambda: digitize(self.state)),
            ("Export", lambda: exporteru(self.state))
        ]

        for i, (text, cmd) in enumerate(buttons):
            self.control_panel.rowconfigure(i, weight = 1)

            b = ttk.Button(self.control_panel, text = text, command = cmd, padding = (14, 6))
            b.grid(row = i, column = 0, sticky = "nsew", padx = 12, pady = 6)
            
        
        # ttk.Button(self.control_panel, text = "Load Image", command=lambda: load_image(self.state)).pack(fill = "x", pady = 4)
        # ttk.Button(self.control_panel, text="Choose Scales", command=lambda: choose_scales(self.state)).pack(fill="x", pady=4)
        # ttk.Button(self.control_panel, text = "Calibrate Axes", command=lambda: calibrate_axes(self.state)).pack(fill = "x", pady = 4)
        # ttk.Button(self.control_panel, text = "Graph Type", command=lambda: Affines(self.state)).pack(fill="x", pady=4)
        # ttk.Button(self.control_panel, text = "Digitize", command=lambda: digitize(self.state)).pack(fill = "x", pady = 4)
        # ttk.Button(self.control_panel, text = "Export", command=lambda: exporteru(self.state)).pack(fill = "x", pady = 4)
        # ttk.Button(self.control_panel, text = "Run_FPD", command=self.run_FPD).pack(fill = "x", pady = 4)

        # Right panel (workspace)
        self.workspace = ttk.Frame(self.mainframe)
        self.workspace.grid(row= 0, column = 1, sticky = "nsew")

        # Then put matplotlib in dat werkspoice
        self.fig, self.ax = plot.subplots()
        self.ax.set_title("Oi, you need an image!")

        self.canvas = FigureCanvasTkAgg(self.fig, master = self.workspace)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill = "both", expand = True)

        self.state = FPDState(ax = self.ax, fig = self.fig, root = self)

        # self.workspace = ttk.Frame(self.mainframe)
        # self.workspace.pack(side="right", fill="both", expand=True)

        # self.workspace_placeholder = ttk.Label(
        #    self.workspace,
        #    text="Workspace\n(Things will happen here)",
        #    foreground="gray",
        #    anchor="center",
        #    font=("Segoe UI", 12)
        # )
        # self.workspace_placeholder.pack(fill="both", expand=True)

    # ------------------------
    # Status bar
    # ------------------------
    def _build_status_bar(self):
        self.status = ttk.Label(
            self,
            text="Ready",
            anchor="w",
            relief="sunken",
            padding=(6, 2)
        )
        self.status.pack(side="bottom", fill="x")

    def run_FPD(self):
        print(type(self))

        from CopyFPD import (
            load_image,
            choose_scales,
            calibrate_axes,
            Affines,
            digitize,
            exporteru,
        )

        state = self.state

        if not load_image(state):
            return
        if not choose_scales(state):
            return
        if not calibrate_axes(state):
            return
        if not Affines(state):
            return
        if not digitize(state):
            return
        if not exporteru(state):
            return

        self.canvas.draw_idle()


if __name__ == "__main__":
    app = UI()
    app.mainloop()

# print("UI is:", UI)