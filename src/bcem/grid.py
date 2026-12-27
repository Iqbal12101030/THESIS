# Copyright 2019 Chloe Leach (GNU GPL v3). Modified version, see README.md.
# License: ../../LICENSE
"""grid"""

def _grid_at(grid, x, y):
    if x < 0 or y < 0:
        raise IndexError("Grid index outside domain")
    return grid[x][y]


def _clear_grid(grid):
    for col in grid:
        for y in range(len(col)):
            col[y] = 0


def zero_vars(s):
    """Zero vars"""
    for z in range(s.MaxBeachLength):
        for name in ("X", "Y", "XRock", "YRock", "XBehind", "YBehind",
                     "XRockBehind", "YRockBehind"):
            getattr(s, name)[z] = -1
        s.InShadow[z] = "?"
        s.ShorelineAngle[z] = -999
        s.UpWind[z] = "?"
        s.VolumeAcrossBorder[z] = 0.0
        s.ActualVolumeAcross[z] = 0.0


def find_beach_cells(s, x_start):
    """Find beach cells"""
    ystart = s.ymax - 1  #   stand far out at sea in column 1 and walk toward land until you touch it
    while _grid_at(s.AboveWater, x_start, ystart) == 0:
        ystart -= 1
    s.X[0], s.Y[0] = x_start, ystart
    s.XBehind[0], s.YBehind[0] = s.X[0], s.Y[0]
    while _grid_at(s.AboveWater, x_start + 1, ystart) == 0:  # do the same in column 2
        ystart -= 1
    s.X[1], s.Y[1] = x_start + 1, ystart
    s.XBehind[1], s.YBehind[1] = s.X[0], s.Y[0]
    z = 1  #  from then on, look only at the neighbours of the last point to find the next one. Repeat until the right edge.
    while s.X[z] < s.pbEnd - 1 and z < s.MaxBeachLength - 1:
        z += 1
        s.NextX = s.NextY = s.BehindX = s.BehindY = -2
        find_next_cell(s, s.X[z - 1], s.Y[z - 1], z - 1)
        s.X[z], s.Y[z], s.XBehind[z], s.YBehind[z] = s.NextX, s.NextY, s.BehindX, s.BehindY
        if s.NextX < 1 or (s.NextX == s.X[0] and s.NextY == s.Y[0]) or z > s.MaxBeachLength - 2:
            s.FellOffArray = "y"
            zero_vars(s)
            return
    s.TotalBeachCells, s.FellOffArray = z, "n"


def find_tide_beach_cells(s, x_start):
    """Find tide beach cells"""
    for i in (0, 1):
        ystart = s.ymax - 1
        while _grid_at(s.AboveWater, x_start + i, ystart) == 0:
            ystart -= 1
        s.X[i], s.Y[i] = x_start + i, ystart + 1
        s.XBehind[i], s.YBehind[i] = s.X[0], s.Y[0]
    z = 1
    while s.X[z] < s.pbEnd - 1 and z < s.MaxBeachLength - 1:
        z += 1
        s.NextX = s.NextY = s.BehindX = s.BehindY = -2
        find_next_tide_cell(s, s.X[z - 1], s.Y[z - 1], z - 1)
        s.X[z], s.Y[z], s.XBehind[z], s.YBehind[z] = s.NextX, s.NextY, s.BehindX, s.BehindY
        if s.NextX < 1 or (s.NextX == s.X[0] and s.NextY == s.Y[0]) or z > s.MaxBeachLength - 2:
            s.FellOffArray = "y"
            zero_vars(s)
            return
    s.TotalBeachCells, s.FellOffArray = z, "n"
    if s.counter == 0:
        s.initialX[:len(s.X)] = s.X
        s.initialY[:len(s.Y)] = s.Y
    _clear_grid(s.ShorelineCell)
    for i in range(s.TotalBeachCells):
        s.ShorelineCell[s.X[i]][s.Y[i]] = 1


def find_rock_cells(s, x_start):
    """Find rock cells"""
    ystart = s.ymax - 1
    for i in (0, 1):
        while _grid_at(s.AllRock, x_start + i, ystart) == 0:
            ystart -= 1
        ystart += 1
        s.XRock[i], s.YRock[i] = x_start + i, ystart
        s.XRockBehind[i], s.YRockBehind[i] = s.XRock[0], s.YRock[0]
    z = 1
    while s.XRock[z] < s.pbEnd - 1 and z < s.MaxBeachLength - 1:
        z += 1
        s.NextRockX = s.NextRockY = s.BehindRockX = s.BehindRockY = -2
        find_next_rock_cell(s, s.XRock[z - 1], s.YRock[z - 1], z - 1)
        s.XRock[z], s.YRock[z] = s.NextRockX, s.NextRockY
        s.XRockBehind[z], s.YRockBehind[z] = s.BehindRockX, s.BehindRockY
        if (s.NextRockX < 1 or (s.NextRockX == s.XRock[0] and s.NextRockY == s.YRock[0])
                or z > s.MaxBeachLength - 2):
            s.FellOffRockArray = "y"
            zero_vars(s)
            return
    s.TotalRockCells, s.FellOffRockArray = z, "n"


def find_next_cell(s, x, y, z):
    """Find next cell"""
    if (s.Y[z - 1] == s.Y[z])  and  (s.X[z - 1] == s.X[z] - 1):
        if (_grid_at(s.AboveWater, x, y + 1)) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x + 1, y + 1)) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x + 1, y)) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x + 1, y - 1)) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x, y - 1)) == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x - 1, y - 1)) == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
    elif (s.Y[z - 1] == s.Y[z] + 1)  and  (s.X[z - 1] == s.X[z] - 1):
        if (_grid_at(s.AboveWater, x + 1, y + 1)) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x + 1, y)) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x + 1, y - 1)) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x, y - 1)) == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x - 1, y - 1))  == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x - 1, y))  == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
    elif (s.Y[z - 1] == s.Y[z] + 1)  and  (s.X[z - 1] == s.X[z]):
        if (_grid_at(s.AboveWater, x + 1, y)) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x + 1, y - 1)) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x, y - 1)) == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x - 1, y - 1)) == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x - 1, y))  == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x - 1, y + 1)) == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
    elif (s.Y[z - 1] == s.Y[z] + 1)  and  (s.X[z - 1] == s.X[z] + 1):
        if (_grid_at(s.AboveWater, x + 1, y - 1)) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x, y - 1))  == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x - 1, y - 1)) == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x - 1, y)) == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x - 1, y + 1))  == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x, y + 1)) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
    elif (s.Y[z - 1] == s.Y[z])  and  (s.X[z - 1] == s.X[z] + 1):
        if (_grid_at(s.AboveWater, x, y - 1)) == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x - 1, y - 1)) == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x - 1, y)) == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x - 1, y + 1))  == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x, y + 1)) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x + 1, y + 1)) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
    elif (s.Y[z - 1] == s.Y[z] - 1)  and  (s.X[z - 1] == s.X[z] + 1):
        if (_grid_at(s.AboveWater, x - 1, y - 1)) == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x - 1, y)) == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x - 1, y + 1)) == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x, y + 1)) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x + 1, y + 1)) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x + 1, y)) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x + 2, y) == 1  or  _grid_at(s.AboveWater, x + 2, y - 1) == 1  or  _grid_at(s.AboveWater, x + 2, y + 1) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
    elif (s.Y[z - 1] == s.Y[z] - 1)  and  (s.X[z - 1] == s.X[z]):
        if (_grid_at(s.AboveWater, x - 1, y)) == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x - 1, y + 1)) == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x, y + 1) ) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x + 1, y + 1)) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x + 1, y)) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x + 1, y - 1)) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
    elif (s.Y[z - 1] == s.Y[z] - 1)  and  (s.X[z - 1] == s.X[z] - 1):
        if (_grid_at(s.AboveWater, x - 1, y + 1)) == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x, y + 1)) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x + 1, y + 1)) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x + 1, y)) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x + 1, y - 1)) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x, y - 1)) == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
    if getattr(s, "TurnBack", False): s.NextX, s.NextY, s.BehindX, s.BehindY = s.X[z-1], s.Y[z-1], max(0, s.X[z-1]-1), s.Y[z-1]  # tip of a one-cell-wide spit: go back

def find_next_tide_cell(s, x, y, z):
    """Find next tide cell"""
    a = 1
    b = 1
    if (s.Y[z - a] == s.Y[z])  and  (s.X[z - a] == s.X[z] - a):
        getOut = 0
        while getOut == 0:
            if _grid_at(s.AboveWater, x, y + b) == 1:
                s.NextX = x
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y + b) == 1:
                s.NextX = x + b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y) == 1:
                s.NextX = x + b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y - b) == 1:
                s.NextX = x + b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y - b) == 1:
                s.NextX = x
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y - b) == 1:
                s.NextX = x - b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y) == 1:
                s.NextX = x - b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            else:
                b += 1
                getOut = 0
    elif (s.Y[z - a] == s.Y[z] + a)  and  (s.X[z - a] == s.X[z] - a):
        getOut = 0
        while getOut == 0:
            if _grid_at(s.AboveWater, x + b, y + b) == 1:
                s.NextX = x + b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y) == 1:
                s.NextX = x + b
                s.NextY = y
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y - b) == 1:
                s.NextX = x + b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y - b) == 1:
                s.NextX = x
                s.NextY = y - b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y - b) == 1:
                s.NextX = x - b
                s.NextY = y - b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y) == 1:
                s.NextX = x - b
                s.NextY = y
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y + b) == 1:
                s.NextX = x - b
                s.NextY = y + b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            else:
                b += 1
                getOut = 0
    elif (s.Y[z - a] == s.Y[z] + a)  and  (s.X[z - a] == s.X[z]):
        getOut = 0
        while getOut == 0:
            if _grid_at(s.AboveWater, x + b, y) == 1:
                s.NextX = x + b
                s.NextY = y
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y - b) == 1:
                s.NextX = x + b
                s.NextY = y - b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y - b) == 1:
                s.NextX = x
                s.NextY = y - b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y - b) == 1:
                s.NextX = x - b
                s.NextY = y - b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y) == 1:
                s.NextX = x - b
                s.NextY = y
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y + b) == 1:
                s.NextX = x - b
                s.NextY = y + b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y + b) == 1:
                s.NextX = x
                s.NextY = y + b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            else:
                b += 1
                getOut = 0
    elif (s.Y[z - a] == s.Y[z] + a)  and  (s.X[z - a] == s.X[z] + a):
        getOut = 0
        while getOut == 0:
            if _grid_at(s.AboveWater, x + b, y - b) == 1:
                s.NextX = x + b
                s.NextY = y - b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y - b) == 1:
                s.NextX = x
                s.NextY = y - b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y - b) == 1:
                s.NextX = x - b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y) == 1:
                s.NextX = x - b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y + b) == 1:
                s.NextX = x - b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y + b) == 1:
                s.NextX = x
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y + b) == 1:
                s.NextX = x + b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            else:
                b += 1
                getOut = 0
    elif (s.Y[z - a] == s.Y[z])  and  (s.X[z - a] == s.X[z] + a):
        getOut = 0
        while getOut == 0:
            if _grid_at(s.AboveWater, x, y - b) == 1:
                s.NextX = x
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y - b) == 1:
                s.NextX = x - b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y) == 1:
                s.NextX = x - b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y + b) == 1:
                s.NextX = x - b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y + b) == 1:
                s.NextX = x
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y + b) == 1:
                s.NextX = x + b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y) == 1:
                s.NextX = x + b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                return
            else:
                b += 1
                getOut = 0
    elif (s.Y[z - a] == s.Y[z] - a)  and  (s.X[z - a] == s.X[z] + a):
        getOut = 0
        while getOut == 0:
            if _grid_at(s.AboveWater, x - b, y - b) == 1:
                s.NextX = x - b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y) == 1:
                s.NextX = x - b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y + b) == 1:
                s.NextX = x - b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y + b) == 1:
                s.NextX = x
                s.NextY = y + b
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y + b) == 1:
                s.NextX = x + b
                s.NextY = y + b
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y) == 1:
                s.NextX = x + b
                s.NextY = y
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y - b) == 1:
                s.NextX = x + b
                s.NextY = y - b
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            else:
                b += 1
                getOut = 0
    elif (s.Y[z - a] == s.Y[z] - a)  and  (s.X[z - a] == s.X[z]):
        getOut = 0
        while getOut == 0:
            if _grid_at(s.AboveWater, x - b, y) == 1:
                s.NextX = x - b
                s.NextY = y
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y + b) == 1:
                s.NextX = x - b
                s.NextY = y + b
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y + b) == 1:
                s.NextX = x
                s.NextY = y + b
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y + b) == 1:
                s.NextX = x + b
                s.NextY = y + b
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y) == 1:
                s.NextX = x + b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y - b) == 1:
                s.NextX = x + b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y - b) == 1:
                s.NextX = x
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            else:
                b += 1
                getOut = 0
    elif (s.Y[z - a] == s.Y[z] - a)  and  (s.X[z - a] == s.X[z] - a):
        getOut = 0
        while getOut == 0:
            if _grid_at(s.AboveWater, x - b, y + b) == 1:
                s.NextX = x - b
                s.NextY = y + b
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y + b) == 1:
                s.NextX = x
                s.NextY = y + b
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y + b) == 1:
                s.NextX = x + b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y) == 1:
                s.NextX = x + b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y - b) == 1:
                s.NextX = x + b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y - b) == 1:
                s.NextX = x
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y - b) == 1:
                s.NextX = x - b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            else:
                b += 1
                getOut = 0
    elif s.X[z - a] < s.X[z]:
        getOut = 0
        while getOut == 0  and  (x + b < s.pbEnd - 1):
            if _grid_at(s.AboveWater, x, y + b) == 1:
                s.NextX = x
                s.NextY = y + b
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y + b) == 1:
                s.NextX = x + b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y) == 1:
                s.NextX = x + b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y - b) == 1:
                s.NextX = x + b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            else:
                b += 1
                getOut = 0
    elif s.X[z - a] > s.X[z]:
        getOut = 0
        while getOut == 0  and  (x - b > 0):
            if _grid_at(s.AboveWater, x, y - b) == 1:
                s.NextX = x
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y - b) == 1:
                s.NextX = x - b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y) == 1:
                s.NextX = x - b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y + b) == 1:
                s.NextX = x - b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            else:
                b += 1
                getOut = 0


def find_next_rock_cell(s, x, y, z):
    """Find next rock cell"""
    if (s.YRock[z - 1] == s.YRock[z])  and  (s.XRock[z - 1] == s.XRock[z] - 1):
        if _grid_at(s.PercentFullRock, x, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x + 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x + 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x + 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x - 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
    elif (s.YRock[z - 1] == s.YRock[z] + 1)  and  (s.XRock[z - 1] == s.XRock[z] - 1):
        if _grid_at(s.PercentFullRock, x + 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x + 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x + 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
        elif _grid_at(s.PercentFullRock, x - 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
        elif _grid_at(s.PercentFullRock, x - 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
    elif (s.YRock[z - 1] == s.YRock[z] + 1)  and  (s.XRock[z - 1] == s.XRock[z]):
        if _grid_at(s.PercentFullRock, x + 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
        elif _grid_at(s.PercentFullRock, x + 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
        elif _grid_at(s.PercentFullRock, x, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
        elif _grid_at(s.PercentFullRock, x - 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
        elif _grid_at(s.PercentFullRock, x - 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
        elif _grid_at(s.PercentFullRock, x - 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
    elif (s.YRock[z - 1] == s.YRock[z] + 1)  and  (s.XRock[z - 1] == s.XRock[z] + 1):
        if _grid_at(s.PercentFullRock, x + 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
        elif _grid_at(s.PercentFullRock, x, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
        elif _grid_at(s.PercentFullRock, x - 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x - 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x - 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
    elif (s.YRock[z - 1] == s.YRock[z])  and  (s.XRock[z - 1] == s.XRock[z] + 1):
        if _grid_at(s.PercentFullRock, x, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x - 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x - 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x - 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x + 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
    elif (s.XRock[z - 1] == s.XRock[z] - 1)  and  (s.YRock[z - 1] == s.YRock[z] + 1):
        if _grid_at(s.PercentFullRock, x - 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x - 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x - 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX + 1
            return
        elif _grid_at(s.PercentFullRock, x + 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX + 1
            return
        elif _grid_at(s.PercentFullRock, x + 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX + 1
            return
    elif (s.YRock[z - 1] == s.YRock[z] - 1)  and  (s.XRock[z - 1] == s.XRock[z]):
        if _grid_at(s.PercentFullRock, x - 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX + 1
            return
        elif _grid_at(s.PercentFullRock, x - 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX + 1
            return
        elif _grid_at(s.PercentFullRock, x, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX + 1
            return
        elif _grid_at(s.PercentFullRock, x + 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX + 1
            return
        elif _grid_at(s.PercentFullRock, x + 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x + 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
    elif (s.YRock[z - 1] == s.YRock[z] - 1)  and  (s.XRock[z - 1] == s.XRock[z] - 1):
        if _grid_at(s.PercentFullRock, x - 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX + 1
            return
        elif _grid_at(s.PercentFullRock, x, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX + 1
            return
        elif _grid_at(s.PercentFullRock, x + 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x + 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x + 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
