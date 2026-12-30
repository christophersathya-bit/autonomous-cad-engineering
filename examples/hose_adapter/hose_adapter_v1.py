"""Hose adapter, 19 to 25, made by the rules in house_rules.md (build123d).
All sizes are in millimeters.   Run:  python hose_adapter_v1.py"""
from build123d import *

SMALL_HOSE, LARGE_HOSE, LENGTH = 19, 25, 60      # given
WALL = 2.5                                       # chosen: a little more than the smallest allowed wall
COLLAR, COLLAR_LENGTH = 31, 6                    # chosen: a 3 mm step stops the large hose
MIN_WALL, ROUNDING = 2.4, 1                      # house rules


def make_adapter():
    end = (LENGTH - COLLAR_LENGTH) / 2
    up = (Align.CENTER, Align.CENTER, Align.MIN)
    body = Cylinder(SMALL_HOSE / 2, end, align=up) + Pos(0, 0, end) * Cylinder(COLLAR / 2, COLLAR_LENGTH, align=up)
    body += Pos(0, 0, end + COLLAR_LENGTH) * Cylinder(LARGE_HOSE / 2, end, align=up)
    touch = {(SMALL_HOSE / 2, 0), (COLLAR / 2, end), (COLLAR / 2, end + COLLAR_LENGTH), (LARGE_HOSE / 2, LENGTH)}
    edges = [e for e in body.edges().filter_by(GeomType.CIRCLE) if (round(e.radius, 3), round(e.arc_center.Z, 3)) in touch]
    assert len(edges) == 4, f"expected 4 edges to round, found {len(edges)}"
    body = fillet(edges, ROUNDING)
    middle = LENGTH / 2
    body -= Cylinder(SMALL_HOSE / 2 - WALL, middle, align=up)
    return body - Pos(0, 0, middle) * Cylinder(LARGE_HOSE / 2 - WALL, middle, align=up)


def measure(path):
    """outside and inside diameters, read from the saved file"""
    part = import_step(path)
    return part, sorted({round(2 * f.radius, 3) for f in part.faces().filter_by(GeomType.CYLINDER)})


if __name__ == "__main__":
    export_step(make_adapter(), "hose_adapter_v1.step")
    part, d = measure("hose_adapter_v1.step")
    small_in, small_out, large_in, large_out, collar = d
    for name, need, got, ok in [("small end", SMALL_HOSE, small_out, small_out == SMALL_HOSE), ("large end", LARGE_HOSE, large_out, large_out == LARGE_HOSE),
                                ("thinnest wall, at least", MIN_WALL, min(small_out - small_in, large_out - large_in) / 2, min(small_out - small_in, large_out - large_in) / 2 >= MIN_WALL),
                                ("length", LENGTH, part.bounding_box().size.Z, abs(part.bounding_box().size.Z - LENGTH) < 0.01)]:
        print(f"{name:24} required {need:6.2f}   measured {got:6.2f}   {'PASS' if ok else 'FAIL'}")
