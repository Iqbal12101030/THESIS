# Derived from CEM2D v1.1, copyright 2019 Chloe Leach (GNU GPL v3).
"""Historical inactive routines, retained for comparison only."""
import math
from .model import _grid_at, _divide, depth_elevation

def find_next_tide_cell_1(s, x, y, z):
    """Direct transcription of archived lines 5914–6594."""
    if (s.Y[z - 1] == s.Y[z])  and  (s.X[z - 1] == s.X[z] - 1):
        if _grid_at(s.AboveWater, x, y + 1) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif _grid_at(s.AboveWater, x + 1, y + 1) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif _grid_at(s.AboveWater, x + 1, y) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif _grid_at(s.AboveWater, x + 1, y - 1) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif _grid_at(s.AboveWater, x, y - 1) == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif _grid_at(s.AboveWater, x - 1, y - 1) == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif _grid_at(s.AboveWater, x - 1, y) == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
    elif (s.Y[z - 1] == s.Y[z] + 1)  and  (s.X[z - 1] == s.X[z] - 1):
        if _grid_at(s.AboveWater, x + 1, y + 1) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif _grid_at(s.AboveWater, x + 1, y) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x + 1, y - 1) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif _grid_at(s.AboveWater, x, y - 1) == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x - 1, y - 1) == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x - 1, y) == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x - 1, y + 1) == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
    elif (s.Y[z - 1] == s.Y[z] + 1)  and  (s.X[z - 1] == s.X[z]):
        if _grid_at(s.AboveWater, x + 1, y) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x + 1, y - 1) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x, y - 1) == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x - 1, y - 1) == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x - 1, y) == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x - 1, y + 1) == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x, y + 1) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
    elif (s.Y[z - 1] == s.Y[z] + 1)  and  (s.X[z - 1] == s.X[z] + 1):
        if _grid_at(s.AboveWater, x + 1, y - 1) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x, y - 1) == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x - 1, y - 1) == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif _grid_at(s.AboveWater, x - 1, y) == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif _grid_at(s.AboveWater, x - 1, y + 1) == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif _grid_at(s.AboveWater, x, y + 1) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif _grid_at(s.AboveWater, x + 1, y + 1) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
    elif (s.Y[z - 1] == s.Y[z])  and  (s.X[z - 1] == s.X[z] + 1):
        if _grid_at(s.AboveWater, x, y - 1) == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif _grid_at(s.AboveWater, x - 1, y - 1) == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif _grid_at(s.AboveWater, x - 1, y) == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif _grid_at(s.AboveWater, x - 1, y + 1) == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif _grid_at(s.AboveWater, x, y + 1) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif _grid_at(s.AboveWater, x + 1, y + 1) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif _grid_at(s.AboveWater, x + 1, y) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
    elif (s.Y[z - 1] == s.Y[z] - 1)  and  (s.X[z - 1] == s.X[z] + 1):
        if _grid_at(s.AboveWater, x - 1, y - 1) == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif _grid_at(s.AboveWater, x - 1, y) == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif _grid_at(s.AboveWater, x - 1, y + 1) == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif _grid_at(s.AboveWater, x, y + 1) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x + 1, y + 1) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x + 1, y) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x + 1, y - 1) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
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
        if _grid_at(s.AboveWater, x - 1, y) == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x - 1, y + 1) == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x, y + 1) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x + 1, y + 1) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x + 1, y) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif _grid_at(s.AboveWater, x + 1, y - 1) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif _grid_at(s.AboveWater, x, y - 1) == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
    elif (s.Y[z - 1] == s.Y[z] - 1)  and  (s.X[z - 1] == s.X[z] - 1):
        if _grid_at(s.AboveWater, x - 1, y + 1) == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x, y + 1) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x + 1, y + 1) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif _grid_at(s.AboveWater, x + 1, y) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif _grid_at(s.AboveWater, x + 1, y - 1) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif _grid_at(s.AboveWater, x, y - 1) == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif _grid_at(s.AboveWater, x - 1, y - 1) == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return


def find_next_tide_cell_jan23(s, x, y, z):
    """Direct transcription of archived lines 6595–7544."""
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
        while getOut == 0  and  (x + b < pbEnd - 1):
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


def oops_im_diffusing_old(s):
    """Original lines 11798–12221: two sweeps before elevation recalculation."""
    for repeat in range(2):
        for x in range(1,s.pbEnd-1):
            for y in range(1,s.ymax-1):
                neighbors=((x,y+1),(x+1,y),(x,y-1),(x-1,y))
                height=[0.0]*4
                stable=[0.0]*4
                for n in range(3):
                    nx,ny=neighbors[n]
                    height[n]=max(0.0,s.TElevationDomain[x][y]-s.TElevationDomain[nx][ny])
                    stable[n]=max(0.0,(height[n]-4)/2)
                total=sum(stable[:3])
                available=max(height)/2
                change=[0.0]*4
                count=0.0
                for n in range(3):
                    percent=_divide(stable[n],total)*100
                    if math.isnan(percent) or height[n]==0:
                        percent=0.0
                    change[n]=min(percent/100*available,stable[n])
                    count+=change[n]
                s.SedimentChange[x][y]-=count
                for n,(nx,ny) in enumerate(neighbors):
                    s.SedimentChange[nx][ny]+=change[n]
    depth_elevation(s)
