"""The clean version of a worn knob, and its distance to a rough scan (build123d).
The scan is simulated: noise everywhere and one worn place on the outside. All sizes are in millimeters.   Run:  python worn_knob.py"""
from pathlib import Path

from build123d import *

HERE = Path(__file__).parent
WIDTH, HEIGHT, SHAFT, SHAFT_DEPTH, ACROSS_FLAT = 40, 18, 6, 12, 4.5     # the flat is uncertain (4.5 or 4.6): measure the real shaft
UP = (Align.CENTER, Align.CENTER, Align.MIN)


def make_knob():
    shaft = Cylinder(SHAFT / 2, SHAFT_DEPTH, align=UP) - Pos(ACROSS_FLAT - SHAFT / 2, 0) * Box(SHAFT, SHAFT, SHAFT_DEPTH, align=(Align.MIN, Align.CENTER, Align.MIN))
    return Cylinder(WIDTH / 2, HEIGHT, align=UP) - shaft


def scan_points(path=HERE / "worn_knob_scan.stl"):
    """all corners of the triangles in a binary STL file"""
    import struct
    data = Path(path).read_bytes(); count = int.from_bytes(data[80:84], "little"); points = set()
    for i in range(count):
        v = struct.unpack_from("<9f", data, 96 + 50 * i); points |= {tuple(round(c, 4) for c in v[k:k + 3]) for k in (0, 3, 6)}
    return sorted(points)


def worn_by(points):
    """how much is missing on the round outside, at the worst place"""
    return WIDTH / 2 - min(r for r in ((x * x + y * y) ** .5 for x, y, z in points) if r > WIDTH / 4)


def middle_error(knob, points):
    """middle distance of the scan points to the surface of the clean knob"""
    skin = Shell(knob.faces())
    return sorted(skin.distance_to(Vertex(*p)) for p in points)[len(points) // 2]


if __name__ == "__main__":
    knob = make_knob(); export_step(knob, "worn_knob_rebuilt.step"); points = scan_points()
    print(f"{len(points)} scan points: middle distance {middle_error(knob, points):.3f} mm, worn place {worn_by(points):.2f} mm deep")
