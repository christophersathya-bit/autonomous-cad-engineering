"""An adapter plate, and an inspection that compares any plate file with the brief (build123d).
plate_with_errors.step holds three errors on purpose. All sizes are in millimeters.   Run:  python adapter_plate.py"""
import math
from pathlib import Path

from build123d import *

LENGTH, WIDTH, THICK, CENTRE_HOLE, SCREW_HOLE, TOLERANCE = 100, 60, 8, 25, 6.5, 0.1
SCREWS = [(-40, -20), (-40, 20), (40, -20), (40, 20)]


def make_plate():
    up = (Align.CENTER, Align.CENTER, Align.MIN)
    plate = Box(LENGTH, WIDTH, THICK, align=up) - Cylinder(CENTRE_HOLE / 2, THICK, align=up)
    return plate - Locations(*SCREWS) * Cylinder(SCREW_HOLE / 2, THICK, align=up)


def make_plate_with_errors():
    """too thin, and one screw hole is too narrow and in the wrong place"""
    up = (Align.CENTER, Align.CENTER, Align.MIN)
    plate = Box(LENGTH, WIDTH, 7.5, align=up) - Cylinder(CENTRE_HOLE / 2, 7.5, align=up)
    plate -= Locations(*SCREWS[:3]) * Cylinder(SCREW_HOLE / 2, 7.5, align=up)
    return plate - Pos(38.5, 20) * Cylinder(3, 7.5, align=up)


def inspect(plate):
    """compare with the brief: (what, required, measured, pass)"""
    size, near = plate.bounding_box().size, lambda a, b: abs(a - b) <= TOLERANCE
    holes = [(f.axis_of_rotation.position, 2 * f.radius) for f in plate.faces().filter_by(GeomType.CYLINDER)]
    rows = [("solids", 1, len(plate.solids())), ("length", LENGTH, size.X), ("width", WIDTH, size.Y), ("thickness", THICK, size.Z), ("holes", 5, len(holes))]
    rows = [(n, need, round(got, 3), near(need, got)) for n, need, got in rows]
    for x, y, d in [(0, 0, CENTRE_HOLE)] + [(x, y, SCREW_HOLE) for x, y in SCREWS]:
        p, got = min(holes, key=lambda h: math.dist((h[0].X, h[0].Y), (x, y)))
        rows.append((f"hole at {x}, {y}", d, (round(p.X, 3), round(p.Y, 3), round(got, 3)), near(p.X, x) and near(p.Y, y) and near(got, d)))
    return rows


if __name__ == "__main__":
    export_step(make_plate(), "plate.step"); export_step(make_plate_with_errors(), "plate_with_errors.step")
    for file in ("plate.step", "plate_with_errors.step"):
        print(f"\n{file}")
        for what, need, got, ok in inspect(import_step(file)):
            print(f"  {'PASS' if ok else 'FAIL'}  {what:16} required {need}, measured {got}")
