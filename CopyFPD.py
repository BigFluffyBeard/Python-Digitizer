import numpy as numpy
import matplotlib.pyplot as plot
import pandas as pandas
import logging 

from tkinter import filedialog, simpledialog, messagebox

from choices import ask_choice

# A sort of container for stuff and things
class FPDState:
    def __init__(self, ax, fig, root):
        self.ax = ax
        self.fig = fig
        self.root = root

        self.image = None
        self.x_scale = None
        self.y_scale = None

        self.px = None
        self.py = None
        self.Xvalues = None
        self.Yvalues = None

        self.x_pixel = []
        self.y_pixel = []

        self.Xp = None
        self.Yp = None
        self.Xr = None
        self.Yr = None

        self.mapX = None
        self.mapY = None


#
# Pylon (You must click additional points!)         My life for Pylons!
#
def Pylon(prompt_title, n, ax):
    fig = ax.figure
    print(f"{prompt_title}: Click {n} points...")

    points = numpy.zeros((n, 2))
    idx = 0
    markers = []

    def on_Click(event):
        nonlocal idx
        if event.inaxes != ax or idx >= n:
            return
        
        points[idx] = [event.xdata, event.ydata]
        m, = ax.plot(event.xdata, event.ydata, 'rx', markersize = 8)
        markers.append(m)
        fig.canvas.draw_idle()

        idx += 1
        if idx == n:
            fig.canvas.stop_event_loop()

    cld = fig.canvas.mpl_connect("button_press_event", on_Click)

    fig.canvas.start_event_loop(timeout=-1)

    fig.canvas.mpl_disconnect(cld)
    #while idx < n:
    #    plot.pause(0.01)

    return points


#
# DuctTape (making sure things are even, steven)    Mythbusters were right. 
#
def duct_tape(X, Y, numpoints = None, parent = None):
    X = numpy.asarray(X, dtype = float)
    Y = numpy.asarray(Y, dtype = float)

    dx = numpy.diff(X)
    dy = numpy.diff(Y)

    seg_length = numpy.hypot(dx, dy)
    s = numpy.concatenate(([0.0], numpy.cumsum(seg_length)))
    total_length = s[-1]

    if numpoints is None:
        ans = simpledialog.askstring(
            "Total Points", "Oi, how many points ya want?",
            initialvalue = "100", parent = parent
        )

        if ans is None:
            return None, None
        
        try:
            numpoints = int(ans)
            if numpoints < 2:
                raise ValueError
            
        except ValueError:
            messagebox.showerror(
                "Invalid input",
                "Oi, the amount of points you have needs to be an intger ≥ 2"
            )
            return None, None
    
    s_even = numpy.linspace(0, total_length, numpoints)

    x_i = numpy.interp(s_even, s, X)
    y_i = numpy.interp(s_even, s, Y)

    return x_i, y_i

# Duct-tape but for the polar situation ----------------------
def Polar_tape(Xp, Yp, x0, y0, parent):
    dx = Xp - x0
    dy = y0 - Yp    # thi backwards wei of putting it corrects for matplotlib's top-down y-axis
    R_pixel = numpy.sqrt(dx**2 + dy**2)
    Theta_pixel = numpy.arctan2(dy, dx)

    # Resampling to pixel space
    Theta_pixel = numpy.unwrap(Theta_pixel)
    order = numpy.argsort(Theta_pixel)
    Theta_sorted = Theta_pixel[order]
    R_sorted = R_pixel[order]

    target_n = simpledialog.askinteger("Resample (Polar)?", "How many points u want?", initialvalue = len(Theta_pixel), parent = parent)
    if not target_n: return None, None
    
    Theta_interp = numpy.linspace(Theta_sorted[0], Theta_sorted[-1], target_n)
    R_interp = numpy.interp(Theta_interp, Theta_sorted, R_sorted)
    
    Xr_pix = x0 + R_interp * numpy.cos(Theta_interp)
    Yr_pix = y0 - R_interp * numpy.sin(Theta_interp)

    return Xr_pix, Yr_pix

# Pick your favorite! -------------------------------------
def load_image(state: FPDState):
    filename = filedialog.askopenfilename(
        title = "Pick your favorite!",
        filetypes = [("Image Files", "*.png *.jpg *.jpeg *.tif *.gif *.bmp")]
    )
    if not filename:
        return
    
    state.image = plot.imread(filename)
    # fig, ax = plot.subplots()

    ax = state.ax
    fig = state.fig

    # clear before re-use
    ax.clear()

    ax.imshow(state.image, origin = "upper")

    # ax.imshow(image, origin = "upper")  # explicit orientation
    h, w = state.image.shape[:2]
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)
    ax.set_aspect("equal")

    ax.set_title("Image Loaded")
    ax.set_xlabel("x (pixels)")
    ax.set_ylabel("y (pixels)")

    fig.canvas.draw_idle()
    # plot.show(block = False)


def choose_scales(state: FPDState):
    # Pick ur favorite ------

    graph_types = ["Cartesian", "Polar"]
    graph_type = ask_choice(parent = state.root, title = "Graph type", label = "Oi, wut kinda graph u workin with?", options = graph_types)
    state.graph_type = graph_type

    # Cartesian side ---------------------
    if graph_type == "Cartesian":

        scaleoptions = ["Linear", "Log10", "Reciprocal"]

        x_scale = ask_choice(parent = state.root, title = "x-scale", label = "How you want ur x-axis?", options = scaleoptions)

        y_scale = ask_choice(parent = state.root, title = "y-scale", label = "How you want ur y-axis?", options = scaleoptions)

        if x_scale is None or y_scale is None:
            return
    
        state.x_scale = x_scale
        state.y_scale = y_scale

        # Clear polar fields
        state.mapR = None
        state.mapTheta = None

        return True
    
    # Polar side of things

    elif graph_type == "Polar":

        # Clear x/y stuff
        state.x_scale = None
        state.y_scale = None

        # From here, affines should default to θ and r
        return True
    
    # x_scale = simpledialog.askstring(
    #     "X-axis scale", f"What do you want your x-axis to be? {scaleoptions}", initialvalue = "Linear", parent = state.root
    # )

    # y_scale = simpledialog.askstring(
    #     "Y-axis scale", f"What do you want your y-axis to be? {scaleoptions}", initialvalue = "Linear", parent = state.root
    # )
    
    # x_scale = x_scale.capitalize()
    # y_scale = y_scale.capitalize()

    # if x_scale not in scaleoptions or y_scale not in scaleoptions:
    #     messagebox.showerror(
    #         "Invalid scale", f"Scales must be one of {scaleoptions}", parent = state.root
    #     )
    #     return False
    


def choose_coordinates(state: FPDState):
    mode = simpledialog.askstring(
        "Coordinate System",
        "Coordinate system? (Cartesian / Polar)",
        initialvalue="Cartesian",
        parent=state.root
    )
    if mode is None:
        return False

    mode = mode.capitalize()
    if mode not in ("Cartesian", "Polar"):
        messagebox.showerror("Invalid", "Choose Cartesian or Polar", parent=state.root)
        return False

    state.graph_type = mode
    return True

def calibrate_axes(state: FPDState):
    print("GRAPH TYPE =", getattr(state, "graph_type", None))

    if getattr(state, "graph_type", "Cartesian") == "Polar":
        return calibrate_polar(state)
    else:
        return calibrate_cartesian(state)

# Cartesian axes calibration --------------------------------------
def calibrate_cartesian(state: FPDState):
    ax = state.ax
    fig = state.fig

    # x-axis
    ax.set_title("Click two points on the x-axis (min to max)")
    fig.canvas.draw_idle()
    state.root.update_idletasks()

    px_raw = Pylon("X-axis calibration", 2, ax)
    px = px_raw[:, 0]

    xvalues = simpledialog.askstring("X calibration", "x-axis [min max]", initialvalue = "0 1", parent = state.root)

    if xvalues is None:
        return  False
    
    Xvalues = numpy.fromstring(xvalues, sep = " ")
    if Xvalues.size != 2:
        messagebox.showerror("Invalid Input", "Ya plum done gone dagon did it now!", parent = state.root)
        return False

    # y-axis
    ax.set_title("Now ye be doin' the same thing, except for the y-axis!")
    fig.canvas.draw_idle()
    state.root.update_idletasks()

    py_raw = Pylon("Y-axis calibration", 2, ax)
    py = py_raw[:, 1]

    yvalues = simpledialog.askstring("Y calibration", "y-axis [min max]", initialvalue = "0 1", parent = state.root)

    if yvalues is None:
        return False
    
    Yvalues = numpy.fromstring(yvalues, sep = " ")
    if Yvalues.size !=2:
        messagebox.showerror("Invalid Input", "Bruh...dew it again!", parent = state.root)
        return False

    if not messagebox.askyesno("Axis calibration", "Oi! You sure about that?", parent = state.root):
        return False
    
    state.px = px
    state.py = py
    state.Xvalues = Xvalues
    state.Yvalues = Yvalues

    ax.set_title("Good job, brah!")
    fig.canvas.draw_idle()

    return True

# polar axes calibration --------------------------------
def calibrate_polar(state: FPDState):
    ax = state.ax
    fig = state.fig

    # get a center
    ax.set_title("Click the polar origin")
    fig.canvas.draw_idle()

    center = Pylon("Polar Center", 1, ax)[0]
    x0, y0 = center
    state.polar_origin = (x0, y0)

    # radius r
    ax.set_title("Click two points on the rame ray (rmin --> rmax)")
    fig.canvas.draw_idle()

    rp_raw = Pylon("Radius calibration", 2, ax)

    # math stuff for polar coords
    dx = rp_raw[:, 0] - x0
    dy = y0 - rp_raw[:, 1]      # this one is flipped due to how matplotlib handles things
    rpixels = numpy.sqrt(dx**2 + dy**2)

    rvalues = simpledialog.askstring("Radius calibration", "r [min -> max]", initialvalue = " 0 1", parent = state.root)
    if rvalues is None:
        return False
    
    Rvalues = numpy.fromstring(rvalues, sep = " ")
    if Rvalues.size !=2:
        messagebox.showerror("Invalid", "Oi, you need two points to make a ray!", parent = state.root)
        return False
    
    # angle
    ax.set_title("Click two points at the same radius")
    fig.canvas.draw_idle()

    thetap_raw = Pylon("Angle calibration", 2, ax)

    dx = thetap_raw[:, 0] - x0
    dy = y0 - thetap_raw[:, 1]

    thetap = numpy.arctan2(dy, dx)
    theta_pixel = numpy.mod(thetap, 2 * numpy.pi)

    # ensure pixel gap matches value gap
    d_val = Thetavalues[1] - Thetavalues[0]
    d_px = theta_pixel[1] - theta_pixel[0]

    if abs(d_px) > numpy.pi:
        # in the event you click across the 0/360 axis
        if d_px > 0:
            theta_pixel[1] -= 2 * numpy.pi
        else:
            theta_pixel[1] += 2 * numpy.pi

    thetavalues = simpledialog.askstring("Angle calibration", "theta [min -> max] (degrees)", initialvalue = "0 360", parent = state.root)
    if thetavalues is None:
        return False
    
    Thetavalues = numpy.deg2rad(numpy.fromstring(thetavalues, sep=" "))
    if Thetavalues.size != 2:
        messagebox.showerror("Invalid", "Oi, you need to for an angle!", parent = state.root)
        return False
    
    # save
    state.x0, state.y0 = x0, y0
    state.r_pixels = rpixels
    state.Rvalues = Rvalues
    state.theta_pixels = theta_pixel
    state.ThetaValues = Thetavalues

    # Debugin' shit
    print(f"Pixel Origin: ({x0}, {y0})")
    print(f"DEBUG: R-Pixels: {state.r_pixels} mapped to {state.Rvalues}")
    print(f"DEBUG: Theta-Pixels (rad): {state.theta_pixels} mapped to {numpy.rad2deg(state.ThetaValues)} degrees")
    d_px = state.theta_pixels[1] - state.theta_pixels[0]
    d_val = state.ThetaValues[1] - state.ThetaValues[0]
    print(f"DEBUG: 1 pixel change in angle = {numpy.rad2deg(d_val/d_px):.4f} degrees")

    ax.set_title("Good job lad, ya've completed your polar calibration!")
    fig.canvas.draw_idle()

    return True


# Affine transforms ----------------------------------
def Affines(state: FPDState):

    if state.graph_type == "Cartesian":

        if any(v is None for v in (state.px, state.py, state.Xvalues, state.Yvalues, state.x_scale, state.y_scale )):

            messagebox.showerror("Missing Data", "Oi, you gotta calibrate dem der' axes, brah!", parent = state.root)
            return False
        
        def get_linear(v, vdata, p):
            return (numpy.diff(vdata) / numpy.diff(p)) * (v - p[0] + vdata[0])
        
        def get_log(v, vdata, p):
            return 10 ** ( ((v - p[0]) * (numpy.log10(vdata[1]) - numpy.log10(vdata[0])) / numpy.diff(p)) + numpy.log10(vdata[0]) )
        
        def get_reciprocal(v, vdata, p):
            return 1 / ( ((v - p[0]) * (1 / vdata[1] - 1 / vdata[0]) / numpy.diff(p)) + 1 / vdata[0] )
        
        mapX_dict = {
            "Linear": lambda v: get_linear(v, state.Xvalues, state.px),
            "Log10": lambda v: get_log(v, state.Xvalues, state.px),
            "Reciprocal": lambda v: get_reciprocal(v, state.Xvalues, state.px),
        }

        mapY_dict = {
            "Linear": lambda v: get_linear(v, state.Yvalues, state.py),
            "Log10": lambda v: get_log(v, state.Yvalues, state.py),
            "Reciprocal": lambda v: get_reciprocal(v, state.Yvalues, state.py),
        }

        state.mapX = mapX_dict[state.x_scale]
        state.mapY = mapY_dict[state.y_scale]

        return True
    
    # Polar side of things ----------
    elif state.graph_type == "Polar":

        if any(v is None for v in (state.x0, state.y0, state.r_pixels, state.Rvalues, state.theta_pixels, state.ThetaValues)):
            messagebox.showerror("Missing Data", "Oi, you gotta calibrate ur axes brah!", parent = state.root)
            return False
        
        x0, y0 = state.x0, state.y0

        def mapR(xp, yp):
            dx = xp - x0
            dy = y0 - yp
            r_pix = numpy.sqrt(dx**2 + dy**2)
            return ((state.Rvalues[1] - state.Rvalues[0]) / (state.r_pixels[1] - state.r_pixels[0]) * (r_pix - state.r_pixels[0]) + state.Rvalues[0])
        
        def mapTheta(xp, yp):
            dx = xp - x0
            dy = y0 - yp
            theta_p = numpy.arctan2(dy, dx)       # This here is a problem, make sure you unwrap this
            theta_pix = numpy.mod(theta_p, 2 * numpy.pi)

            mapped = ((state.ThetaValues[1] - state.ThetaValues[0]) / (state.theta_pixels[1] - state.theta_pixels[0])) * (theta_pix - state.theta_pixels[0]) + state.ThetaValues[0]

            # Debug: Show me da angles
            print(f"Pix_Angle: {numpy.rad2deg(theta_pix):.1f} -> Mapped_Angle: {numpy.rad2deg(mapped):.1f}")

            return mapped

        state.mapR = mapR
        state.mapTheta = mapTheta
        return True

# I think this one splains' itself
def digitize(state: FPDState):
    ax = state.ax
    fig = state.fig

    if state.image is None:
        messagebox.showerror("No Image", "Oi, you can't digitize an image without the image!", parent = state.root)
        return False
    
    state.x_pixel.clear()
    state.y_pixel.clear()

    marks = []

    def on_click(event):
        if event.inaxes != ax:
            return
        
        state.x_pixel.append(event.xdata)
        state.y_pixel.append(event.ydata)

        m, = ax.plot(event.xdata, event.ydata, 'r+')
        marks.append(m)
        fig.canvas.draw_idle()

    def on_key(event):
        if event.key in ("backspace", "delete") and state.x_pixel:
            state.x_pixel.pop()
            state.y_pixel.pop()

            # bit of a guardrail against crashing
            if marks:
                marks.pop().remove()
            fig.canvas.draw_idle()

        
        elif event.key == "enter":
            fig.canvas.stop_event_loop()
    
    cid_click = fig.canvas.mpl_connect("button_press_event", on_click)
    cid_key = fig.canvas.mpl_connect("key_press_event", on_key)

    ax.set_title("Hello. My name is Inigo Montoya. You loaded an image. Prepare to click. (Enter = finish, backspace/delete = undo)")

    fig.canvas.start_event_loop(timeout=-1)

    fig.canvas.mpl_disconnect(cid_click)
    fig.canvas.mpl_disconnect(cid_key)

    if len(state.x_pixel) < 2:
        messagebox.showerror("You have not enough points!", "Points are the powerhouse of the program!", parent = state.root)
        return False
    
    state.Xp = numpy.asarray(state.x_pixel, dtype = float)
    state.Yp = numpy.asarray(state.y_pixel, dtype = float)

    do_resample = messagebox.askyesno("Resample Points", "Do you want to smooth this out with a lerp function?", parent = state.root)

    if do_resample:
        # Need to account for polar lerping as well
        if state.graph_type == "Polar":
            Xr, Yr = Polar_tape(state.Xp, state.Yp, state.x0, state.y0, parent=state.root)

        else:   # else do cartesian resample
            Xr, Yr = duct_tape(state.Xp, state.Yp, parent = state.root)

        if Xr is None or Yr is None:
            state.Xr = None
            state.Yr = None
        else:
            state.Xr = Xr
            state.Yr = Yr

    else:
        state.Xr = None 
        state.Yr = None

    preview = []

    if state.Xr is not None:
        preview = ax.plot(state.Xr, state.Yr, 'ro', markersize = 4, label = "Lerp", zorder = 10)
        ax.legend()
        fig.canvas.draw_idle()

        ok = messagebox.askyesno("Preview", "Oi, these look good?", parent = state.root)

        if not ok:
            for p in preview:
                p.remove()
            
            fig.canvas.draw_idle()
            state.Xr = None
            state.Yr = None

    return True

# Exporteru -----------------------------------------------------
def exporteru(state: FPDState):
    is_cartesian = getattr(state, "graph_type", "Cartesian") == "Cartesian"
    is_polar = getattr(state, "graph_type", "Cartesian") == "Polar"

    # default gaurdrail
    polar_mode = None

    if is_cartesian:
        if state.mapX is None or state.mapY is None:
            messagebox.showerror("Not ready", "Oi, you gotta get ur axes straight first.", parent = state.root)
            return False
        
    elif is_polar:
        if state.mapR is None or state.mapTheta is None:
            messagebox.showerror("Not ready", "Oi, ya gotta get ur polar axes straight first.", parent = state.root)
            return False

    if state.Xp is None or state.Yp is None:
        messagebox.showerror("Not Ready", "Oi, you gotta digitize some points first!", parent=state.root)
        return False
    
    # prioritizing lerp points if they exist
    Xp = state.Xr if state.Xr is not None and len(state.Xr) > 0 else state.Xp
    Yp = state.Yr if state.Yr is not None and len(state.Yr) > 0 else state.Yp

    # Transforming
    if is_cartesian:
        X = state.mapX(Xp)
        Y = state.mapY(Yp)
    elif is_polar:
        R = state.mapR(Xp, Yp)
        Theta = state.mapTheta(Xp, Yp)

        polar_mode = simpledialog.askstring("Polar Output", "Export as:\nCartesian or Polar?", initialvalue = "Cartesian", parent = state.root)
        if not polar_mode: return False

        polar_mode = polar_mode.capitalize()
    
        if polar_mode == "Cartesian":
            X = R * numpy.cos(Theta)
            Y = R * numpy.sin(Theta)
    
        else:
            X, Y = Theta, R

    # Output mode
    outputmode = simpledialog.askstring("Output", "Wut u want, m8? Curve or Geometry?", initialvalue = "Curve", parent = state.root)
    if not outputmode: return False
    
    outputmode = outputmode.capitalize()

    if outputmode == "Curve":
        out = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")], parent=state.root)
        if out:
            df = pandas.DataFrame({"Theta/X": X, "R/Y": Y})
            df.to_csv(out, index = False)
            return True
    
    elif outputmode == "Geometry":
        if is_polar and polar_mode == "Polar":
            messagebox.showerror("Invalid", "It's not a good idea to be mixin polar and cartesian coordinates.", parent = state.root)
            return False
        
        out = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("TXT", "*.txt")], parent=state.root)

        if out:
            slip = simpledialog.askfloat("Slip Rate", "Slip rate for all segments:", initialvalue=0.0, parent=state.root)

            with open(out, "w") as f:

                f.write("# x1\tz1\tx2\tz2\tslip_rate\n")

                for i in range(len(X) - 1):

                    f.write(f"{X[i]:.6f}\t{Y[i]:.6f}\t{X[i+1]:.6f}\t{Y[i+1]:.6f}\t{slip:.3f}\n")

            return True

    else:
        messagebox.showerror("Invalid Output", "Output must be 'Curve' or 'Geometry'", parent=state.root)
        return False

    return True

#
# FPD (the big boi)
#
# def freeplotdigitizercopy(ax, fig, root):
    # root = Tk()
    # root.withdraw()

    # output ------------------------------------------------
    outputmode = simpledialog.askstring(
        "Output",
        "Output type? (Curve/Geometry)",
        initialvalue = "Curve"
    )

    if outputmode is None:
        return
    
    outputmode = outputmode.capitalize()
    
    # Reticals --------------------------------------------------
    h_cross, = ax.plot([numpy.nan, numpy.nan], [numpy.nan, numpy.nan], 'm-', lw = 1)
    v_cross, = ax.plot([numpy.nan, numpy.nan], [numpy.nan, numpy.nan], 'm-', lw = 1)

    def update_crosshair(event):
        if event.inaxes != ax:
            return
        
        h_cross.set_data(ax.get_xlim(), [event.ydata, event.ydata])
        v_cross.set_data([event.xdata, event.xdata], ax.get_ylim())
        fig.canvas.draw_idle()

    fig.canvas.mpl_connect("motion_notify_event", update_crosshair)

    # Axis Calibration ---------------------------------------------

    # Time for the magical pain-in-the-ass affine transforms and mapping functions ----------
    def get_linear(v, vdata, p):    # Linear affine
        return (numpy.diff(vdata) / numpy.diff(p)) * (v - p[0] + vdata[0])
    
    def get_log(v, vdata, p):       # Logarithmic affine (base 10)
        return 10 ** ( ((v - p[0]) * (numpy.log10(vdata[1]) - numpy.log10(vdata[0])) / numpy.diff(p)) + numpy.log10(vdata[0]) )
    
    def get_reciprocal(v, vdata, p):        # reciprocal affine
        return 1 / ( ((v - p[0]) * (1 / vdata[1] - 1 / vdata[0]) / numpy.diff(p)) + 1 / vdata[0] )
    
    mapX_dict = {
        "Linear": lambda v: get_linear(v, Xvalues, px),
        "Log10": lambda v: get_log(v, Xvalues, px),
        "Reciprocal": lambda v: get_reciprocal(v, Xvalues, px),
    }

    mapY_dict = {
        "Linear": lambda v: get_linear(v, Yvalues, py),
        "Log10": lambda v: get_log(v, Yvalues, py),
        "Reciprocal": lambda v: get_reciprocal(v, Yvalues, py),
    }

    mapX = mapX_dict[x_scale]
    mapY = mapY_dict[y_scale]

    # Now all we gotta do is digitize dis sheeyit ---------------------
    x_pixel, y_pixel, marks = [], [], []

    def on_click(event):
        if event.inaxes != ax:
            return
        x_pixel.append(event.xdata)
        y_pixel.append(event.ydata)
        m, = ax.plot(event.xdata, event.ydata, 'r+')
        marks.append(m)
        fig.canvas.draw_idle()

    def on_key(event):
        if event.key in("backpace", "delete") and x_pixel:
            x_pixel.pop()
            y_pixel()
            marks.pop().removal()
            fig.canvas.draw_idle()
        elif event.key == "enter":
            fig.canvas.stop_event_loop()
        
    cid_click = fig.canvas.mpl_connect("button_press_event", on_click)
    cid_key = fig.canvas.mpl_connect("key_press_event", on_key)

    ax.set_title(
        "Looks like it's time to click some points, lil' bro. (Enter = finish, andbackspace/delete = undo)"
    )
    fig.canvas.start_event_loop(timeout =-1)

    fig.canvas.mpl_disconnect(cid_click)
    fig.canvas.mpl_disconnect(cid_key)

    # It's mappin' time! -----------------------------------------------
    Xp = numpy.array(x_pixel)
    Yp = numpy.array(y_pixel)

    do_resample = messagebox.askyesno(
        "Resample Points",
        "Do you want evenly spaced points?"
    )

    if do_resample:
        Xpr, Ypr = duct_tape(Xp, Yp, parent = root)

        print(f"Let's see waht the damage is. {Xpr}")
        print(f"after duct tape - Xpr: {Xpr}, Ypr: {Ypr}")

        if Xpr is None or Ypr is None:
            print(f"Went to if xp, yp: {Xp}, Ypr: {Yp}")
            # if you cancelled the resampling, it keeps the og points
            pass
        else:
            print(f"Went to else xp, yp: {Xp}, Ypr: {Yp}")
            # Xpr, Ypr = Xp, Yp            

    for m in marks:
        m.remove()

    print(f" before preview points - Xpr: {Xpr}, Ypr: {Ypr}")
    
    # preview of resampling points, so you can see what ur savin'
    preview_points = ax.plot(
        Xpr, Ypr,
        'ro',
        markersize = 4,
        label = "Resampled Points",
        zorder = 10
    )

    # plot.show()

    ax.legend()
    fig.canvas.draw_idle()

    ok = messagebox.askyesno(
        "Preview",
        "Oi bruv, these look good?"
    )

    if not ok:
        # Abort!
        for p in preview_points:
            p.remove()
        fig.canvas.draw_idle()
        return
    
    X = mapX(Xpr)
    Y = mapY(Ypr)

    # Output modes (specific ways to output data) -------------------------
    if outputmode == "Curve":
        out = filedialog.asksaveasfilename(
            defaultextension = ".csv", filetypes = [("CSV", "*.csv")]
        )
        if not out:
            return
        
        df = pandas.DataFrame({"X": X, "Y": Y})
        df.to_csv(out, index = False)

    else:
        out = filedialog.asksaveasfilename(
            defaultextension = ".txt", filetype = [("TXT", "*.txt")]
        )
        if not out:
            return
        
        slip = simpledialog.askfloat(
            "Slip Rate",
            "Slip rate for all....segments:",
            initialvalue = 0.0
        )

        with open(out, "w") as f:
            f.write("# x1\tz1\tx2\tz2\tslip_rate\n")
            for i in range(len(X) - 1):
                f.write(
                    f"{X[i]:.4f} \t{Y[i]:.4f}\t"
                    f"{X[i + 1]:.4f} \t{Y[i + 1]:.4f}\t"
                    f"{slip:.2f}\n"
                )

    plot.close(fig)

# if __name__ == "__main__":
    # freeplotdigitizercopy()

