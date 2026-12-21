"""Compact Tkinter interface layout. No numerical-model operations belong here."""
import tkinter as tk
from tkinter import ttk


def build(app):
    """Keep the elevation map visible beside scrollable model controls."""
    heading = ttk.Frame(app, padding=(8, 1, 8, 8))
    heading.pack(fill="x")
    ttk.Label(heading, text="Iqbal Coastal Evolution Model", font=("Segoe UI", 16, "bold"),
              foreground="#183b55").pack(side="left")
    ttk.Label(heading, text="ICEM · CEM2D reference",
              foreground="#64758a", font=("Segoe UI", 9)).pack(
                  side="right", pady=(6, 0))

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
    app.load_button = ttk.Button(actions, text="Load DEM", command=app.load)
    app.load_button.grid(
        row=0, column=0, sticky="ew", padx=(0, 5), pady=(0, 5))
    app.run_button = ttk.Button(actions, text="Run", command=app.run,
                                style="Accent.TButton")
    app.run_button.grid(row=0, column=1, sticky="ew", pady=(0, 5))
    ttk.Button(actions, text="Pause", command=app.pause).grid(
        row=1, column=0, sticky="ew", padx=(0, 5))
    app.save_button = ttk.Button(actions, text="Save DEM", command=app.save)
    app.save_button.grid(row=1, column=1, sticky="ew")
    app.progress = ttk.Progressbar(sidebar, maximum=100)
    app.progress.pack(fill="x", pady=(0, 3))
    app.progress_label = tk.StringVar(value="Not started")
    ttk.Label(sidebar, textvariable=app.progress_label,
              style="Hint.TLabel").pack(anchor="w", pady=(0, 8))

    scroll_shell = ttk.Frame(sidebar)
    scroll_shell.pack(fill="both", expand=True)
    scroll = tk.Canvas(scroll_shell, bg="#f3f6fa", borderwidth=0,
                       highlightthickness=0, width=319)
    # A restrained, wider scrollbar: muted blue handle on a pale track.
    scrollbar = ttk.Scrollbar(scroll_shell, orient="vertical",
                              style="Coastal.Vertical.TScrollbar",
                              command=scroll.yview)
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
        # Tk on Linux generates button-4/5 rather than MouseWheel events.
        widget.bind("<Button-4>", lambda event: scroll.yview_scroll(-1, "units"), add="+")
        widget.bind("<Button-5>", lambda event: scroll.yview_scroll(1, "units"), add="+")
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

    def option(parent, row, label, variable, command=None):
        """An explicit checkmark instead of the platform-dependent X indicator."""
        control = tk.Checkbutton(
            parent, variable=variable, indicatoron=False, anchor="w",
            bd=0, relief="flat", highlightthickness=1,
            highlightbackground="#cfdce6", highlightcolor="#247296",
            font=("Segoe UI", 9), padx=9, pady=5, cursor="hand2",
            command=command)
        control.grid(row=row, column=0, columnspan=2, sticky="ew", pady=3)

        def refresh(*_):
            selected = variable.get()
            control.configure(
                text=("✓  " if selected else "○  ") + label,
                bg="#dfedf5" if selected else "#edf2f6",
                fg="#174e70" if selected else "#4f6175",
                activebackground="#d0e5f1",
                activeforeground="#174e70",
                selectcolor="#dfedf5")
        variable.trace_add("write", refresh)
        refresh()
        return control

    terrain = group("Input & simulation")
    ttk.Label(terrain, text="Elevation grid (100 m ASCII)",
              style="Field.TLabel").grid(row=0, column=0, columnspan=2, sticky="w")
    ttk.Entry(terrain, textvariable=app.dem_path).grid(
        row=1, column=0, columnspan=2, sticky="ew", pady=(4, 3))
    app.example_button = ttk.Button(terrain, text="Example DEM",
                                    command=app.load_example)
    app.example_button.grid(row=2, column=0, sticky="w", pady=(0, 6))
    app.browse_button = ttk.Button(terrain, text="Browse...", command=app.browse)
    app.browse_button.grid(row=2, column=1, sticky="e", pady=(0, 6))
    ttk.Label(terrain, text="Numerical reference", style="Field.TLabel").grid(
        row=3, column=0, columnspan=2, sticky="w")
    ttk.Combobox(terrain, textvariable=app.profile, state="readonly",
                 values=("Original executable", "Archived source")).grid(
        row=4, column=0, columnspan=2, sticky="ew", pady=(3, 6))
    field(terrain, 5, "Simulate for (days)", app.steps)
    field(terrain, 6, "Map update interval (days)", app.map_interval)
    ttk.Label(terrain, text="One model step represents one simulated day. "
              "Map frames may be combined for smooth performance.",
              style="Hint.TLabel", wraplength=275).grid(
                  row=7, column=0, columnspan=2, sticky="w", pady=(2, 2))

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
    option(water, 0, "Include tides", app.do_tides)
    field(water, 1, "Min. tide (m)", app.low_tide)
    field(water, 2, "Tidal range (m)", app.tidal_range)
    option(water, 3, "Include sea-level rise", app.do_slr)
    field(water, 4, "SLR (m)", app.slr)
    field(water, 5, "Years", app.slr_years)
    option(water, 6, "Apply SLR in yearly steps", app.step_slr)

    display = group("Map layers")
    for row, (label, variable) in enumerate((
        ("Initial coastline", app.show_initial),
        ("Sea-connected waterline", app.show_current),
        ("Focus on coast", app.focus),
        ("Elevation color scales", app.show_colorbar))):
        option(display, row, label, variable, app.draw)

    bind_wheel(form)
