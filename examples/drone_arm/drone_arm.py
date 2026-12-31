"""The lightest drone arm as a model, found by lightest.py (build123d).   Run:  python drone_arm.py"""
from build123d import *
from lightest import search


def make_tube(outside, wall, length=180):
    return Rot(0, 90, 0) * (Cylinder(outside / 2, length) - Cylinder(outside / 2 - wall, length))


if __name__ == "__main__":
    mass, outside, wall, stress, moves = search()[0]
    arm = make_tube(outside, wall); export_step(arm, "drone_arm.step")
    print(f"outside {outside}, wall {wall}: {mass} g, and {arm.volume * 2.70 / 1000:.1f} g measured on the model; {stress} MPa, end moves {moves} mm")
