"""Simple Python replacement interface for the CEM2D reference engine.

This is not a pixel-for-pixel port of the original Windows Forms application.
Run: python -m src.cem2d_python.gui
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from . import model, io


class CEM2DApp(ttk.Frame):
    def __init__(self, master):
        super().__init__(master,padding=10)
        self.pack(fill="both",expand=True)
        self.state=None
        self.header=None
        self.running=False
        self.dem_path=tk.StringVar()
        self.height=tk.StringVar(value="1.7")
        self.period=tk.StringVar(value="8")
        self.angle=tk.StringVar(value="0")
        self.steps=tk.StringVar(value="100")
        self.status=tk.StringVar(value="Load a complete 100 m ASCII DEM.")
        controls=ttk.Frame(self)
        controls.pack(fill="x")
        ttk.Label(controls,text="DEM").grid(row=0,column=0,sticky="w")
        ttk.Entry(controls,textvariable=self.dem_path,width=55).grid(row=0,column=1,columnspan=3,sticky="ew")
        ttk.Button(controls,text="Browse",command=self.browse).grid(row=0,column=4)
        for i,(label,var) in enumerate([("Height (m)",self.height),("Period (s)",self.period),
                                       ("Angle (deg)",self.angle),("Steps",self.steps)]):
            ttk.Label(controls,text=label).grid(row=1,column=i,sticky="w")
            ttk.Entry(controls,textvariable=var,width=12).grid(row=2,column=i,sticky="ew")
        for i,(label,action) in enumerate([("Load",self.load),("Run",self.run),
                                          ("Pause",self.pause),("Save DEM",self.save)]):
            ttk.Button(controls,text=label,command=action).grid(row=3,column=i,sticky="ew")
        self.canvas=tk.Canvas(self,width=700,height=450,background="#f4f4f4")
        self.canvas.pack(fill="both",expand=True,pady=8)
        ttk.Label(self,textvariable=self.status).pack(anchor="w")
        self.canvas.bind("<Configure>",lambda event:self.draw())

    def browse(self):
        path=filedialog.askopenfilename(filetypes=[("ASCII DEM","*.asc *.txt *.dat"),("All files","*")])
        if path:
            self.dem_path.set(path)

    def load(self):
        self.pause()
        try:
            dem,header=io.read_dem(self.dem_path.get())
            if float(header["cellsize"])!=100:
                raise ValueError("The archived reference model uses 100 m cells")
            s=model.create_state(len(dem),len(dem[0]))
            model.load_dem(s,dem)
            self.state,self.header=s,header
            self.status.set(f"Loaded {s.xmax} × {s.ymax} cells")
            self.draw()
        except (ValueError,OSError,KeyError,IndexError) as e:
            messagebox.showerror("Load failed",str(e))

    def run(self):
        if self.running:
            return
        if self.state is None:
            self.load()
            if self.state is None:
                return
        try:
            s=self.state
            s.manual_height=float(self.height.get())
            s.manual_period=float(self.period.get())
            s.manual_angle=float(self.angle.get())
            steps=int(self.steps.get())
            if s.manual_height<=0 or s.manual_period<=0 or steps<1:
                raise ValueError("Height, period and steps must be positive")
            s.StopAfter=s.counter+steps-1
            self.running=True
            self.after(1,self.tick)
        except ValueError as e:
            messagebox.showerror("Invalid settings",str(e))

    def tick(self):
        if not self.running or self.state is None:
            return
        s=self.state
        old=s.counter
        try:
            proceed=model.advance_wave_cycle(s)
            self.status.set(f"Iteration {s.counter}; water level {s.WaterLevel:.3f} m")
            self.draw()
            if not proceed or s.counter==old:
                self.running=False
                if s.counter==old:
                    self.status.set("Stopped: original shoreline search could not continue.")
            else:
                self.after(1,self.tick)
        except (ValueError,IndexError,OverflowError) as e:
            self.running=False
            messagebox.showerror("Simulation stopped",str(e))

    def pause(self):
        self.running=False

    def draw(self):
        if self.state is None:
            return
        s=self.state
        self.canvas.delete("all")
        scale=max(1,min(self.canvas.winfo_width()//s.xmax,self.canvas.winfo_height()//s.ymax))
        # One pixel per grid cell, enlarged with nearest-neighbour interpolation.
        self.image=tk.PhotoImage(width=s.xmax,height=s.ymax)
        for y in range(s.ymax):
            colors=["#c5ab80" if s.AboveWater[x][s.ymax-1-y]==1 else "#5ba6ca"
                    for x in range(s.xDisplayStart,s.xDisplayEnd)]
            self.image.put("{"+" ".join(colors)+"}",to=(0,y))
        self.display_image=self.image.zoom(scale,scale)
        self.canvas.create_image(0,0,image=self.display_image,anchor="nw")

    def save(self):
        if self.state is None:
            return
        path=filedialog.asksaveasfilename(defaultextension=".asc",filetypes=[("ASCII DEM","*.asc")])
        if path:
            try:
                io.write_dem(path,self.state,self.header)
            except OSError as e:
                messagebox.showerror("Save failed",str(e))


def main():
    root=tk.Tk()
    root.title("CEM2D Python reference")
    CEM2DApp(root)
    root.mainloop()


if __name__=="__main__":
    main()
