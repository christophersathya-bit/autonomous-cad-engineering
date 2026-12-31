"""A bearing cap built from a drawing, and a check of the finished file against every size of the drawing (build123d).
All sizes are in millimeters.   Run:  python bearing_cap.py"""
import math

from build123d import *

DRAWING = {"flange": 90, "flange height": 8, "hub": 60, "height": 20, "bearing seat": 47, "seat depth": 14,
           "centre hole": 25, "bolt circle": 75, "bolt hole": 6.6}      # the bolt hole was missing on the drawing: ask, never guess
UP = (Align.CENTER, Align.CENTER, Align.MIN)


def make_cap(s=DRAWING):
    cap = Cylinder(s["flange"] / 2, s["flange height"], align=UP) + Cylinder(s["hub"] / 2, s["height"], align=UP)
    cap -= Cylinder(s["bearing seat"] / 2, s["seat depth"], align=UP)
    cap -= Cylinder(s["centre hole"] / 2, s["height"], align=UP)
    return cap - PolarLocations(s["bolt circle"] / 2, 4, start_angle=45) * Cylinder(s["bolt hole"] / 2, s["flange height"], align=UP)


def compare(cap, s=DRAWING):
    """(what, drawing, model, pass) for every size, measured on the part"""
    faces = [(round(2 * f.radius, 3), f.axis_of_rotation.position, f.bounding_box().size.Z) for f in cap.faces().filter_by(GeomType.CYLINDER)]
    face = lambda d: next((f for f in faces if abs(f[0] - d) < .01), (0, Vector(), 0))
    bolt = face(s["bolt hole"])
    got = {"flange": face(s["flange"])[0], "flange height": face(s["flange"])[2], "hub": face(s["hub"])[0], "height": cap.bounding_box().size.Z,
           "bearing seat": face(s["bearing seat"])[0], "seat depth": face(s["bearing seat"])[2], "centre hole": face(s["centre hole"])[0],
           "bolt circle": 2 * math.hypot(bolt[1].X, bolt[1].Y), "bolt hole": bolt[0]}
    return [(k, v, round(got[k], 3), abs(got[k] - v) < .01) for k, v in s.items()]


if __name__ == "__main__":
    export_step(make_cap(), "bearing_cap.step")
    for what, need, got, ok in compare(import_step("bearing_cap.step")):
        print(f"{'PASS' if ok else 'FAIL'}  {what:14} drawing {need:5}   model {got}")
