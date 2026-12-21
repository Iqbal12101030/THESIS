"""gui"""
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
        self.target_iteration=None
        self._tick_after_id=None
        self.dem_path=tk.StringVar()
        self.height=tk.StringVar(value="1.7")
        self.period=tk.StringVar(value="8")
        self.angle=tk.StringVar(value="0")
        self.steps=tk.StringVar(value="100")
        self.status=tk.StringVar(value="Ready | load a complete 100 m ASCII DEM.")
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
            self.target_iteration=None
            self.status.set(f"Ready | iteration 0 (initial, no updates) | {s.xmax} × {s.ymax} cells")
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
            import math
            if (not all(math.isfinite(v) for v in
                        (s.manual_height,s.manual_period,s.manual_angle)) or
                    s.manual_height<=0 or s.manual_period<=0 or steps<1):
                raise ValueError("Finite angle and positive height, period and steps required")
            s.StopAfter=s.counter+steps-1
            self.target_iteration=s.counter+steps
            self.running=True
            self.status.set(f"Running | update {s.counter}/{self.target_iteration} completed")
            self._tick_after_id=self.after(1,self.tick)
        except ValueError as e:
            messagebox.showerror("Invalid settings",str(e))

    def tick(self):
        self._tick_after_id=None
        if not self.running or self.state is None:
            return
        s=self.state
        old=s.counter
        try:
            proceed=model.advance_wave_cycle(s)
            self.draw()
            if s.counter==old:
                self.running=False
                self.status.set(f"Stopped early | iteration {s.counter} | shoreline search failed")
            elif s.counter>=self.target_iteration:
                self.running=False
                self.status.set(f"Completed | iteration {s.counter} | water level {s.WaterLevel:.3f} m")
            elif not proceed:
                self.running=False
                self.status.set(f"Stopped early | iteration {s.counter} of {self.target_iteration}")
            else:
                self.status.set(f"Running | update {s.counter}/{self.target_iteration} completed")
                self._tick_after_id=self.after(1,self.tick)
        except (ValueError,IndexError,OverflowError) as e:
            self.running=False
            self.status.set(f"Error | iteration {s.counter}: {e}")
            messagebox.showerror("Simulation stopped",str(e))

    def pause(self):
        if self._tick_after_id is not None:
            self.after_cancel(self._tick_after_id)
            self._tick_after_id=None
        if self.running and self.state is not None:
            self.status.set(f"Paused | iteration {self.state.counter} | Run starts a new batch")
        self.running=False

    def draw(self):
        if self.state is None:
            return
        s=self.state
        self.canvas.delete("all")
        scale=max(1,min(self.canvas.winfo_width()//s.xmax,self.canvas.winfo_height()//s.ymax))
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
        filename=f"Python_after_{self.state.counter:04d}_updates.asc"
        path=filedialog.asksaveasfilename(initialfile=filename,defaultextension=".asc",
                                          filetypes=[("ASCII DEM","*.asc")])
        if path:
            try:
                io.write_dem(path,self.state,self.header)
                phase=("Running" if self.running else "Completed" if
                       self.target_iteration is not None and
                       self.state.counter>=self.target_iteration else "Ready")
                self.status.set(f"{phase} | saved after {self.state.counter} updates | {path}")
            except OSError as e:
                messagebox.showerror("Save failed",str(e))


def main():
    root=tk.Tk()
    root.title("CEM2D Python reference")
    CEM2DApp(root)
    root.mainloop()


if __name__=="__main__":
    main()
