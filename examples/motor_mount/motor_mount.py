"""Moves four holes in a STEP file that has no history: fill the old holes, drill the new ones, then prove that nothing else changed (build123d).
All sizes are in millimeters.   Run:  python motor_mount.py"""
from pathlib import Path

from build123d import *

HERE, DIAMETER, OLD, NEW = Path(__file__).parent, 3.2, 31, 36       # hole width, old and new distance between the holes


def holes(part, diameter=DIAMETER):
    return [f for f in part.faces().filter_by(GeomType.CYLINDER) if abs(2 * f.radius - diameter) < .01 and abs(f.axis_of_rotation.direction.Z) > .999]


def plugs(distance, bottom, height):
    """four pins that fill holes at this distance"""
    return GridLocations(distance, distance, 2, 2) * Cylinder(DIAMETER / 2, height, align=(Align.CENTER, Align.CENTER, Align.MIN))


def move_holes(part, old=OLD, new=NEW):
    box = holes(part)[0].bounding_box(); up = Pos(0, 0, box.min.Z); height = box.size.Z
    filled = part.solid() + up * plugs(old, 0, height)
    return (filled - up * plugs(new, 0, height)).clean()


def changed_outside_holes(before, after, old=OLD, new=NEW):
    """volume that differs when both parts have all their moved holes filled; 0 means that nothing else changed"""
    box = holes(before)[0].bounding_box(); up = Pos(0, 0, box.min.Z); pins = up * plugs(old, 0, box.size.Z), up * plugs(new, 0, box.size.Z)
    a, b = before.solid() + pins[0] + pins[1], after.solid() + pins[0] + pins[1]
    return sum(d.volume if d else 0 for d in (a - b, b - a))


if __name__ == "__main__":
    before = import_step(HERE / "motor_mount.step"); after = move_holes(before); export_step(after, "motor_mount_new.step")
    print("volume before and after:", round(before.volume, 2), round(after.volume, 2))
    print("difference outside the holes:", round(changed_outside_holes(before, after), 6), "mm3")
