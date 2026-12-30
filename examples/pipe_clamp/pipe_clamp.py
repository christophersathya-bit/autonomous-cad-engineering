"""A two-part pipe clamp, built from a short brief and tested against it (build123d).
All sizes are in millimeters.   Run:  python pipe_clamp.py"""
from build123d import *

BRIEF = dict(pipe_hole=32, wall=4, width=20, gap=2, bolt_hole=5.5, bolt_spacing=50, longest=66, tolerance=0.1)


def make_clamp(b=BRIEF):
    """two equal halves, split at z = 0, pipe along Y"""
    height = b["pipe_hole"] / 2 + b["wall"] - b["gap"] / 2
    lower = Pos(0, 0, -b["gap"] / 2) * Box(b["longest"], b["width"], height, align=(Align.CENTER, Align.CENTER, Align.MAX))
    lower -= Rot(90, 0, 0) * Cylinder(b["pipe_hole"] / 2, 2 * b["width"])
    for x in (-b["bolt_spacing"] / 2, b["bolt_spacing"] / 2):
        lower -= Pos(x, 0, 0) * Cylinder(b["bolt_hole"] / 2, 100)
    return lower, lower.rotate(Axis.Y, 180)


def check(halves, b=BRIEF):
    """measure the finished halves: (name, required, measured, pass)"""
    lower, upper = halves
    box = Compound(children=[lower, upper]).bounding_box()
    round_faces = lower.faces().filter_by(GeomType.CYLINDER)
    pipe = max(round_faces, key=lambda f: f.radius)
    bolts = [f for f in round_faces if f is not pipe and f.radius < pipe.radius - 1]
    x = sorted({round(f.center(CenterOf.BOUNDING_BOX).X, 3) for f in bolts})
    overlap = lower & upper
    rows = [("overlap", 0, sum(s.volume for s in overlap.solids()) if overlap else 0),
            ("pipe hole", b["pipe_hole"], 2 * pipe.radius),
            ("wall above the pipe", b["wall"], box.max.Z - b["pipe_hole"] / 2),
            ("width along the pipe", b["width"], box.size.Y),
            ("gap", b["gap"], lower.distance_to(upper)),
            ("bolt hole", b["bolt_hole"], 2 * bolts[0].radius),
            ("bolt spacing", b["bolt_spacing"], x[-1] - x[0]),
            ("longest side", b["longest"], box.size.X)]
    return [(n, need, got, abs(need - got) <= b["tolerance"]) for n, need, got in rows]


if __name__ == "__main__":
    halves = make_clamp()
    export_step(Compound(children=list(halves)), "pipe_clamp.step")
    for name, need, got, ok in check(halves):
        print(f"{name:22} required {need:6.2f}   measured {got:6.2f}   {'PASS' if ok else 'FAIL'}")
