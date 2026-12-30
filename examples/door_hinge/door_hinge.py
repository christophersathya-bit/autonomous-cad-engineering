"""A door hinge that follows one number: change the height, and knuckles and screw holes move with it (build123d).
All sizes are in millimeters. The hinge is drawn open, with the pin standing up along Z.   Run:  python door_hinge.py 90"""
import sys

from build123d import *

LEAF_W, LEAF_T = 30, 3
PIN_D, CLEARANCE, WALL = 5, 0.2, 2.3      # clearance: free space around the pin
KNUCKLES, AXIAL_GAP = 3, 0.3              # knuckles must be an odd number
SCREW_D = 4.5


def sizes(height):
    """everything that is calculated from the height"""
    knuckle = (height - (KNUCKLES - 1) * AXIAL_GAP) / KNUCKLES
    return {"knuckle": knuckle, "screws": (0.2 * height, 0.8 * height), "barrel": PIN_D / 2 + CLEARANCE + WALL}


def leaf(height, side):
    """side 1: first and last knuckle, points to +X.  side -1: middle knuckles, points to -X"""
    s = sizes(height); r, k = s["barrel"], s["knuckle"]; align = (Align.CENTER, Align.CENTER, Align.MIN)
    free = r + 0.5                        # the plate stays clear of the other leaf's knuckles
    y = -r + LEAF_T / 2
    part = Pos(side * (free + LEAF_W) / 2, y, 0) * Box(LEAF_W - free, LEAF_T, height, align=align)
    for i in range(0 if side == 1 else 1, KNUCKLES, 2):
        z = i * (k + AXIAL_GAP)
        part += Pos(side * (free + 1) / 2, y, z) * Box(free + 1, LEAF_T, k, align=align) + Pos(0, 0, z) * Cylinder(r, k, align=align)
    part -= Cylinder(PIN_D / 2 + CLEARANCE, height, align=align)
    for z in s["screws"]:
        part -= Pos(side * 0.62 * LEAF_W, y, z) * Rotation(90, 0, 0) * Cylinder(SCREW_D / 2, 2 * LEAF_T)
    return part


def make_hinge(height=60):
    pin = Cylinder(PIN_D / 2, height, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return leaf(height, 1), leaf(height, -1), pin


def overlaps(parts):
    """shared volume of every pair of parts: all must be 0"""
    out = []
    for i, a in enumerate(parts):
        for b in parts[i + 1:]:
            c = a & b
            out.append(c.volume if c else 0.0)
    return out


if __name__ == "__main__":
    height = float(sys.argv[1]) if len(sys.argv) > 1 else 60
    parts = make_hinge(height); s = sizes(height)
    export_step(Compound(children=list(parts)), f"door_hinge_{height:g}.step")
    print(f"height {height:g}: knuckle {s['knuckle']:.2f}, screws at {s['screws'][0]:g} and {s['screws'][1]:g}")
    print("solids", [len(p.solids()) for p in parts], "(each must be 1)")
    print("overlaps", [round(v, 6) for v in overlaps(parts)], "(all must be 0)")
