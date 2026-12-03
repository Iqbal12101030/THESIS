# Derived from CEM2D v1.1 © 2019 Chloe Leach, GNU GPL v3.
"""Original numerical reports, separate from the simulation and GUI."""
from pathlib import Path
from .model import PI, _divide, _grid_at


def _run_folder(s, root):
    folder = Path(root)
    if s.autorestart == 1:
        folder /= f"Run_{s.Restart_count}"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _row(values):
    return " ".join(str(v) for v in values)


def _series(folder, name, s, header, values):
    with (folder/name).open("w" if s.counter == 0 else "a") as f:
        if s.counter == 0:
            f.write(header+"\n")
        f.write(_row(values)+"\n")


def _grid_file(path, grid, s, reverse=False):
    ys = range(s.ymax-1, -1, -1) if reverse else range(s.ymax)
    with path.open("w") as f:
        for y in ys:
            f.write(_row(grid[x][y] for x in range(s.pbEnd))+" \n")


def results_data(s, root="OUTPUT_FILES"):
    """Original ResultsData (22325–22731), including historical quirks."""
    folder = _run_folder(s, root)/"Results"
    folder.mkdir(exist_ok=True)
    if s.counter == 0:
        lines = [
            _row([s.counter,s.Asym,s.Highness,"Counter asym highness"]),
            _row([s.counter,s.WaterLevel,s.HighWaterHeight,"Counter Tideslow Tidehigh"]),
            _row([s.counter,s.SLR,s.SLRrate,"Counter SLR SLRrate"]),
            _row([s.counter,s.maxDomainDepth,s.WDThreshold,"Counter MaxDomaiDepth WDThreshold"]),
            "", "Counter WaterLevel", _row([s.counter,s.WaterLevel]),
        ]
        (folder/"Water.out").write_text("\n".join(lines)+"\n")
    else:
        with (folder/"Water.out").open("a") as f:
            f.write(_row([s.counter,s.WaterLevel,s.Asym,s.Highness])+"\n")
    _series(folder,"Sinuosity.out",s,"Counter Sinuosity",
            [s.counter,s.TotalBeachCells/s.pbEnd])
    # Original accumulators are NOT reset between calls.
    for y in range(s.ymax):
        for x in range(s.pbEnd):
            if s.AboveWater[x][y] == 1:
                s.Vol_Dry += s.Volume[x][y]
                s.Cells_Dry += 1
            elif s.AboveWater[x][y] == 0:
                s.Vol_Wet += s.Volume[x][y]
                s.Cells_Wet += 1
    _grid_file(folder/"above_water.out",s.AboveWater,s)
    _grid_file(folder/"Volume.out",s.Volume,s)
    if s.counter == 0:
        _grid_file(folder/"cs_elev.out",s.Volume,s,True)
        # These constants are specific to the authors' original DEM.
        start_cells, start_vol = 96, 149580000
        s.Start_Vol_Wet = s.Vol_Wet+start_vol
        s.Start_Cells_Wet = s.Cells_Wet+start_cells
        s.Start_Vol_Dry = s.Vol_Dry-start_vol
        s.Start_Cells_Dry = s.Cells_Dry-start_cells
        header = ("Counter StartCount_Pert StartVol_Pert\n"+_row([s.counter,start_cells,start_vol])+
                  "\n\n\nCounter CellsWet VolWet CellsDry VolDry")
    else:
        header = ""
    _series(folder,"Vol_WetDry.out",s,header,
            [s.counter,s.Cells_Wet,s.Vol_Wet,s.Cells_Dry,s.Vol_Dry])

    def slope_mean(wet):
        total = 0.0
        x = 0
        for _ in range(4):
            x += s.pbEnd//5
            y = s.ymax-2 if wet else 3
            sx = sy = sxy = sx2 = 0.0
            n = 0
            while _grid_at(s.AboveWater,x,y) == (0 if wet else 1):
                n += 1
                distance = s.CellWidth*n
                elev = s.TElevationDomain[x][y]
                sx += distance
                sy += elev
                sxy += distance*elev
                sx2 += distance*distance
                y += -1 if wet else 1
            total += _divide(n*sxy-sx*sy,n*sx2-sx*sx)
        return total/4 if wet else total/4*-1

    _series(folder,"SF_Slope.out",s,"Counter ShorefaceSlope",[s.counter,slope_mean(True)])
    _series(folder,"B_Slope.out",s,"Counter BeachSlope",[s.counter,slope_mean(False)])
    with (folder/"XY_array.out").open("w" if s.counter==0 else "a") as f:
        if s.counter==0:
            f.write("Counter i X Y\n")
        for i in range(s.TotalBeachCells):
            f.write(_row([s.counter,i,s.X[i],s.Y[i]])+"\n")
        f.write("\n\n")

    lifecycle = previous = iterations = peaks = 0
    cross = along = 0.0
    for y in range(s.ymax-3,2,-1):
        for x in range(4,s.pbEnd-2):
            if s.AboveWater[x][y] == 1 and lifecycle == 0:
                cross, along = y, x
                lifecycle = 1
                iterations += 1
                peaks = 1
            elif (s.AboveWater[x][y] == 1 and lifecycle == 1 and
                  s.AboveWater[x-1][y] == s.AboveWater[x-2][y] == s.AboveWater[x-3][y] == 0):
                peaks += 1
        if lifecycle == 1:
            if (iterations==1 and peaks<3) or peaks>previous:
                previous,peaks=peaks,0
            elif peaks<previous:
                peaks=previous
                break
            else:
                break
    _series(folder,"Lifecycle.out",s,"Counter CrossShore Longshore Peak_count",
            [s.counter,cross,along,peaks])
    _series(folder,"LandformSize.out",s,"Counter LandformSize LandformVol PeakCount",
            [s.counter,_divide(s.Start_Cells_Wet-s.Cells_Wet,peaks),
             _divide(s.Start_Vol_Wet-s.Vol_Wet,peaks),peaks])
    average_y=0
    for i in range(s.TotalBeachCells):
        average_y+=s.Y[i]
    if s.TotalBeachCells>0:
        average_y=int(average_y/s.TotalBeachCells)+1
    feature_vol=feature_cells=0.0
    for y in range(average_y,s.ymax):
        for x in range(s.pbEnd):
            if _grid_at(s.AboveWater,x,y)==1:
                feature_vol+=s.Volume[x][y]
                feature_cells+=1
    _series(folder,"LandformSize_avgShrln.out",s,
            "Counter AverageY TotalLandformSize TotalLandformVol PeakCount Landformsize Landformvol",
            [s.counter,average_y,feature_cells,feature_vol,peaks,
             _divide(feature_vol,peaks),_divide(feature_cells,peaks)])


def wave_out_file(s, root="OUTPUT_FILES"):
    """Original WaveOutFile: first record is radians; later records are -degrees."""
    folder=_run_folder(s,root)
    angle=s.WaveAngle if s.counter==0 else -s.WaveAngle*(180/PI)
    with (folder/"wavedata.out").open("w" if s.counter==0 else "a") as f:
        f.write(_row([angle,s.Period,s.OffShoreWvHt])+"\n")


def sand_output(s, root="OUTPUT_FILES"):
    """Original SandOutput: the accumulated SandAmount is commented out."""
    folder=Path(root)
    folder.mkdir(parents=True,exist_ok=True)
    _grid_file(folder/"TDomain.out",s.TElevationDomain,s,True)
    (folder/"MovedSedVol.dat").write_text(f"{s.counter} 0\n")


def meta_file(s, root="OUTPUT_FILES"):
    """Original MetaFile metadata."""
    folder=Path(root)
    folder.mkdir(parents=True,exist_ok=True)
    fields=[("OffShoreWvHt",s.OffShoreWvHt),("Period",s.Period),("Asym",s.Asym),
            ("Highness",1-s.Highness),("TimeStepValue (counter)",s.counter),("Duration",s.Duration),
            ("SlowWeatherCoeff",s.SlowWeatherCoeff),("FastWeatherCoeff",s.FastWeatherCoeff),
            ("PercentFineFast",s.PercentFineFast),("PercentFineSlow",s.PercentFineSlow),
            ("ErosionRatePerYear",s.ErosionRatePerYear),("coastrotation",s.coastrotation),
            ("waveheightchange",s.waveheightchange),("waveperiodchange",s.waveperiodchange)]
    (folder/"metaFile.out").write_text("".join(f"{k} = {v}\n" for k,v in fields))


def dem_snapshot(s,root="OUTPUT_FILES"):
    """Four original CEMmain DEM output products, including periodic padding."""
    folder=_run_folder(s,root)
    prefix=f"{s.Restart_count}_" if s.autorestart==1 else ""
    header=(f"ncols {s.pbEnd}\nnrows {s.ymax}\nxllcorner 0\nyllcorner 0\n"
            "cellsize 100\nNODATA_value -9999\n")
    names=[f"TElevationDomain_File_{prefix}{s.counter}.dat",
           f"TElevationCS_File_{prefix}{s.counter}.dat",
           f"TElevationCS_Above_{prefix}{s.counter}.dat",f"TElevationCS_Below_{prefix}{s.counter}.dat"]
    from contextlib import ExitStack
    with ExitStack() as stack:
        files=[stack.enter_context((folder/name).open("w")) for name in names]
        for f in files:
            f.write(header)
        for y in range(s.ymax-1,-1,-1):
            for x in range(s.pbEnd):
                e=s.TElevationCS[x][y]
                wet=s.AboveWater[x][y]
                vals=[s.TElevationDomain[x][y],e,
                      e if wet==1 else 0 if wet==0 else -9999,
                      e if wet==0 else 0 if wet==1 else -9999]
                for f,value in zip(files,vals):
                    f.write(str(value)+(" " if wet in (0,1) or f in files[:2] else ""))
            for f in files:
                f.write("\n")


def original_reporter(event,s):
    """Default original numerical report callback. Images belong to the UI."""
    if event=="results":
        results_data(s)
    elif event=="wave":
        wave_out_file(s)
    elif event=="dem":
        dem_snapshot(s)
