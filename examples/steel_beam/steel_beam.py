"""A steel beam calculated by hand, and two steel angles for a stress check in FreeCAD (build123d).
One end is fixed, 100 N push the other end down. All sizes are in millimeters.   Run:  python steel_beam.py"""
from build123d import *

LENGTH, WIDTH, HEIGHT, FORCE, STIFFNESS, LIMIT = 200, 20, 10, 100, 210000, 235      # N and MPa


def by_hand(length=LENGTH, width=WIDTH, height=HEIGHT, force=FORCE):
    """(largest stress in MPa, safety, way down in mm)"""
    second = width * height ** 3 / 12
    stress = force * length * height / 2 / second
    return stress, LIMIT / stress, force * length ** 3 / (3 * STIFFNESS * second)


def make_beam():
    return Box(LENGTH, WIDTH, HEIGHT, align=(Align.MIN, Align.CENTER, Align.CENTER))


def make_angle(corner=0):
    """80 x 80 x 30, 8 thick; corner = radius of the inside corner"""
    corner_at, box = (Align.MIN,) * 3, Box
    angle = (box(8, 30, 80, align=corner_at) + box(80, 30, 8, align=corner_at)).clean()
    return fillet(angle.edges().filter_by(Axis.Y).sort_by_distance((8, 15, 8))[0], corner) if corner else angle


if __name__ == "__main__":
    export_step(make_beam(), "steel_beam.step"); export_step(make_angle(), "angle_sharp.step"); export_step(make_angle(6), "angle_round.step")
    print("by hand: %.1f MPa, safety %.1f, end goes down %.2f mm" % by_hand())
    print('in FreeCAD:  from stresscheck import run;  print(run("steel_beam.step", newton=100, mesh=5))')
