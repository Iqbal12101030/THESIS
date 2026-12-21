"""Compact Tkinter interface layout. No numerical-model operations belong here."""
import tkinter as tk
from tkinter import ttk


def build(app):
    """Keep the elevation map visible beside scrollable model controls."""
    heading = ttk.Frame(app, padding=(8, 1, 8, 8))
    heading.pack(fill="x")
    ttk.Label(heading, text="CEM2D", font=("Segoe UI", 17, "bold"),
              foreground="#183b55").pack(side="left")
    ttk.Label(heading, text="Coastline Evolution Model",
              foreground="#64758a", font=("Segoe UI", 10)).pack(
                  side="left", padx=(14, 0), pady=(6, 0))

    workspace = ttk.Frame(app)
    workspace.pack(fill="both", expand=True)
    sidebar = ttk.Frame(workspace, width=350)
    sidebar.pack(side="left", fill="y", padx=(0, 10))
    sidebar.pack_propagate(False)
    map_panel = ttk.Frame(workspace)
    map_panel.pack(side="left", fill="both", expand=True)
    ttk.Label(map_panel, text="Elevation map",
              font=("Segoe UI", 11, "bold"),
              foreground="#24445d").pack(anchor="w", pady=(1, 7))
    app.canvas = tk.Canvas(map_panel, bg="#ffffff", height=450,
                           highlightthickness=1, highlightbackground="#cbd8e3")
    app.canvas.pack(fill="both", expand=True)

    actions = ttk.Frame(sidebar)
    actions.pack(fill="x", pady=(0, 8))
    actions.columnconfigure(0, weight=1)
    actions.columnconfigure(1, weight=1)
    ttk.Button(actions, text="Load DEM", command=app.load).grid(
        row=0, column=0, sticky="ew", padx=(0, 5), pady=(0, 5))
    ttk.Button(actions, text="Run", command=app.run, style="Accent.TButton").grid(
        row=0, column=1, sticky="ew", pady=(0, 5))
    ttk.Button(actions, text="Pause", command=app.pause).grid(
        row=1, column=0, sticky="ew", padx=(0, 5))
    ttk.Button(actions, text="Save DEM", command=app.save).grid(
        row=1, column=1, sticky="ew")
    app.progress = ttk.Progressbar(sidebar, maximum=100)
    app.progress.pack(fill="x", pady=(0, 3))
    app.progress_label = tk.StringVar(value="Not started")
    ttk.Label(sidebar, textvariable=app.progress_label,
              style="Hint.TLabel").pack(anchor="w", pady=(0, 8))

    scroll_shell = ttk.Frame(sidebar)
    scroll_shell.pack(fill="both", expand=True)
    scroll = tk.Canvas(scroll_shell, bg="#f3f6fa", borderwidth=0,
                       highlightthickness=0, width=319)
    scrollbar = ttk.Scrollbar(scroll_shell, orient="vertical", command=scroll.yview)
    scroll.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    scroll.pack(side="left", fill="both", expand=True)
    form = ttk.Frame(scroll, padding=(2, 2, 8, 10))
    inner = scroll.create_window((0, 0), window=form, anchor="nw")
    form.bind("<Configure>", lambda event: scroll.configure(
        scrollregion=scroll.bbox("all")))
    scroll.bind("<Configure>", lambda event: scroll.itemconfigure(
        inner, width=event.width))

    def wheel(event):
        if event.delta:
            scroll.yview_scroll(-int(event.delta / 120) or
                                (-1 if event.delta > 0 else 1), "units")

    def bind_wheel(widget):
        widget.bind("<MouseWheel>", wheel, add="+")
        for child in widget.winfo_children():
            bind_wheel(child)

    def group(name):
        panel = ttk.LabelFrame(form, text="  " + name + "  ", padding=(9, 7))
        panel.pack(fill="x", pady=(0, 10))
        panel.columnconfigure(1, weight=1)
        return panel

    def field(panel, row, name, variable):
        ttk.Label(panel, text=name, style="Field.TLabel").grid(
            row=row, column=0, sticky="w", padx=(0, 6), pady=4)
        ttk.Entry(panel, textvariable=variable, width=16).grid(
            row=row, column=1, sticky="ew", pady=4)

    terrain = group("Input & simulation")
    ttk.Label(terrain, text="Elevation grid (100 m ASCII)",
              style="Field.TLabel").grid(row=0, column=0, columnspan=2, sticky="w")
    ttk.Entry(terrain, textvariable=app.dem_path).grid(
        row=1, column=0, columnspan=2, sticky="ew", pady=(4, 3))
    ttk.Button(terrain, text="Example DEM", command=app.load_example).grid(
        row=2, column=0, sticky="w", pady=(0, 6))
    ttk.Button(terrain, text="Browse...", command=app.browse).grid(
        row=2, column=1, sticky="e", pady=(0, 6))
    ttk.Label(terrain, text="Numerical reference", style="Field.TLabel").grid(
        row=3, column=0, columnspan=2, sticky="w")
    ttk.Combobox(terrain, textvariable=app.profile, state="readonly",
                 values=("Original executable", "Archived source")).grid(
        row=4, column=0, columnspan=2, sticky="ew", pady=(3, 6))
    field(terrain, 5, "Updates", app.steps)

    waves = group("Wave conditions")
    ttk.Label(waves, text="Forcing mode", style="Field.TLabel").grid(
        row=0, column=0, sticky="w")
    ttk.Combobox(waves, textvariable=app.wave_mode, state="readonly",
                 values=("Manual", "Stochastic", "Wave file"),
                 width=16).grid(row=0, column=1, sticky="ew", pady=4)
    field(waves, 1, "Height (m)", app.height)
    field(waves, 2, "Period (s)", app.period)
    field(waves, 3, "Angle (deg)", app.angle)
    field(waves, 4, "Asymmetry [0-1]", app.asym)
    field(waves, 5, "High-angle [0-1]", app.high_fraction)
    ttk.Label(waves, text="Wave file (angle, period, height)",
              style="Field.TLabel").grid(row=6, column=0, columnspan=2,
                                         sticky="w", pady=(5, 0))
    ttk.Entry(waves, textvariable=app.wave_file).grid(
        row=7, column=0, columnspan=2, sticky="ew", pady=(3, 3))
    ttk.Button(waves, text="Browse...", command=app.browse_wave).grid(
        row=8, column=1, sticky="e")

    water = group("Water levels")
    ttk.Checkbutton(water, text="Tides", variable=app.do_tides).grid(
        row=0, column=0, columnspan=2, sticky="w", pady=(0, 3))
    field(water, 1, "Min. tide (m)", app.low_tide)
    field(water, 2, "Tidal range (m)", app.tidal_range)
    ttk.Checkbutton(water, text="Sea-level rise", variable=app.do_slr).grid(
        row=3, column=0, columnspan=2, sticky="w", pady=(8, 3))
    field(water, 4, "SLR (m)", app.slr)
    field(water, 5, "Years", app.slr_years)
    ttk.Checkbutton(water, text="Yearly stepped SLR",
                    variable=app.step_slr).grid(
                        row=6, column=0, columnspan=2, sticky="w", pady=(5, 0))

    display = group("Map layers")
    for row, (label, variable) in enumerate((
        ("Initial coastline", app.show_initial),
        ("Current waterline", app.show_current),
        ("Focus on coast", app.focus),
        ("Elevation scales", app.show_colorbar))):
        ttk.Checkbutton(display, text=label, variable=variable,
                        command=app.draw).grid(
                            row=row, column=0, columnspan=2, sticky="w", pady=2)

    bind_wheel(form)
