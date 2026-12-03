# Derived from CEM2D v1.1, copyright 2019 Chloe Leach (GNU GPL v3).
"""Archived compatibility functions and configuration I/O.

These functions preserve the original inactive behavior; they are not
additional coastal physics and are not used in the active timestep.
"""
from pathlib import Path
import math
import xml.etree.ElementTree as ET


# These methods have empty executable bodies in the archived C# source.
def age_cells(s): pass
def init_conds(s): pass
def init_normal(s): pass
def init_pert(s): pass
def read_wave_in(s): pass
def remove_fines(s, j, fines): pass
def oops_im_full(s, x, y): pass
def oops_im_empty(s, x, y): pass
def erode_the_beach(s, i): pass
def fix_beach(s): pass
def save_line_to_file(s): pass
def save_sand_to_file(s): pass

def init_wiggly(s): return 0
def init_block(s): return 0
def mass_count(s): return 0.0


def read_config(path):
    """Read the original Parameters XML, retaining all control values as text."""
    root = ET.parse(path).getroot()
    if root.tag != "Parameters":
        raise ValueError("Expected CEM2D Parameters XML")
    return {section.tag: {item.tag: item.text or "" for item in section}
            for section in root}


def write_config(path, sections):
    """Write the original hierarchical control-value format."""
    root = ET.Element("Parameters")
    for name, controls in sections.items():
        section = ET.SubElement(root, name)
        for key, value in controls.items():
            ET.SubElement(section, key).text = str(value)
    ET.indent(root, space="    ")
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def color_hsv_to_rgb(hue, sat, val, previous=(0.0, 0.0, 0.0)):
    """Color_HSVtoRGB, original lines 23228–23299 (degrees, no hue wrapping)."""
    if sat == 0:
        return val, val, val
    sector_pos = hue / 60
    sector = math.floor(sector_pos)
    fraction = sector_pos - sector
    p = val * (1 - sat)
    q = val * (1 - sat * fraction)
    t = val * (1 - sat * (1 - fraction))
    return {0:(val,t,p),1:(q,val,p),2:(p,val,t),
            3:(p,q,val),4:(t,p,val),5:(val,p,q)}.get(sector,previous)


def save_data(s, typeflag, tempcycle, inputheader, root="."):
    """Legacy save_data output, including its unusual dimensions/order.

    DEM.out for flags 1 and 2 intentionally contains blank data rows.
    Do not use this format as an input to the numerical engine.
    """
    if not 1 <= typeflag < 4:
        return
    path = Path(root) / ("DEM_2.out" if typeflag == 3 and tempcycle / 1440 == 0
                         else "OUTPUT_FILES/DEM.out")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as f:
        f.write(f"ncols         {s.xmax}\nnrows         {s.ymax*3}\n")
        for line in inputheader[2:6]:
            f.write(line.rstrip("\r\n") + "\n")
        for x in range(s.xmax):
            if typeflag == 3:
                for y in range(s.ymax):
                    f.write(str(s.PercentFullSand[x][y] + s.PercentFullRock[x][y]) + " ")
            f.write("\n")
