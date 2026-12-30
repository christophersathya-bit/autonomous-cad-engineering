"""A belt pulley with a round groove, a hub and a set screw hole (build123d).
All sizes are in millimeters.   Run:  python belt_pulley.py"""
import math

from build123d import *

OUTSIDE, WIDTH, BELT, BORE, HUB, HUB_LENGTH, SCREW = 60, 14, 6, 10, 24, 8, 4.2


def make_pulley(bore=BORE):
    up = (Align.CENTER, Align.CENTER, Align.MIN)
    pulley = Cylinder(OUTSIDE / 2, WIDTH, align=up) + Pos(0, 0, WIDTH) * Cylinder(HUB / 2, HUB_LENGTH, align=up)
    pulley -= Pos(0, 0, WIDTH / 2) * Torus(OUTSIDE / 2, BELT / 2)
    pulley -= Cylinder(bore / 2, WIDTH + HUB_LENGTH, align=up)
    return pulley - Pos(0, 0, WIDTH + HUB_LENGTH / 2) * Rot(0, 90, 0) * Cylinder(SCREW / 2, HUB, align=up)


def metal_at(pulley, radius, z, angle=135):
    """is there metal at this point? A test asks on both sides of an edge"""
    a = math.radians(angle)
    return any(s.is_inside(Vector(radius * math.cos(a), radius * math.sin(a), z)) for s in pulley.solids())


def bore_is_right(pulley, step=0.1):
    return all(not metal_at(pulley, BORE / 2 - step, z) and metal_at(pulley, BORE / 2 + step, z) for z in (0.2, 7, 15, 21.8))


if __name__ == "__main__":
    good, wide = make_pulley(), make_pulley(10.5)
    export_step(good, "belt_pulley.step")
    print(f"volume {good.volume:.2f}; bore test: {bore_is_right(good)}")
    print(f"bore 10.5: only {100 * (1 - wide.volume / good.volume):.2f} % less volume; bore test: {bore_is_right(wide)}")
