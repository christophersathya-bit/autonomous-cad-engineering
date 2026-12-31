"""A desk lamp with three joints: one named angle for each joint, and the same position by hand (build123d).
A model of the motion, not yet a product: both arms lie in one plane. All sizes are in millimeters.   Run:  python desk_lamp.py"""
from math import cos, radians, sin

from build123d import *

FOOT, FOOT_HEIGHT, PIVOT_HEIGHT, LOWER, UPPER, NECK, SHADE, SHADE_HEIGHT = 150, 15, 35, 220, 180, 40, 90, 60
READING = dict(base=70, elbow=-100, head=30)                      # degrees; the head takes back the other two and stays level
FLATTEST = dict(base=-6.5, elbow=22.6, head=-16.1)                # flat, but not small
ALONG, UP = (Align.MIN, Align.CENTER, Align.CENTER), (Align.CENTER, Align.CENTER, Align.MIN)


def make_lamp(base, elbow, head, shade_down=True):
    """every joint moves everything behind it"""
    turn = lambda angle: Rot(0, -angle, 0)
    first = Pos(0, 0, PIVOT_HEIGHT) * turn(base); second = first * Pos(LOWER, 0, 0) * turn(elbow); third = second * Pos(UPPER, 0, 0) * turn(head)
    pin = Rot(90, 0, 0) * Cylinder(9, 24); arm = lambda length: Box(length, 14, 8, align=ALONG)
    low, high = (SHADE / 2, .15 * SHADE) if shade_down else (.15 * SHADE, SHADE / 2)
    shade = arm(NECK) + Pos(NECK, 0, 0) * Cone(low, high, SHADE_HEIGHT, align=(Align.CENTER, Align.CENTER, Align.MAX))
    foot = Cylinder(FOOT / 2, FOOT_HEIGHT, align=UP) + Pos(0, 0, FOOT_HEIGHT) * Cylinder(9, PIVOT_HEIGHT - FOOT_HEIGHT - 9, align=UP)
    return [foot, first * pin, first * arm(LOWER), second * pin, second * arm(UPPER), third * pin, third * shade]


def head_joint_by_hand(base, elbow, **_):
    """(reach, height) of the last joint"""
    a, b = radians(base), radians(base + elbow)
    return LOWER * cos(a) + UPPER * cos(b), PIVOT_HEIGHT + LOWER * sin(a) + UPPER * sin(b)


def light_goes_down(lamp):
    """the wide side of the shade must be at the bottom: a mistake that no other number shows"""
    box = lamp[-1].bounding_box(); half = Box(500, 500, 1); at = lambda z: (lamp[-1] & Pos(box.center().X, 0, z) * half).volume
    return at(box.min.Z + 5) > at(box.min.Z + SHADE_HEIGHT - 5)


if __name__ == "__main__":
    lamp = make_lamp(**READING); export_step(Compound(children=lamp), "desk_lamp.step")
    joint = lamp[5].center()
    print(f"last joint: model {joint.X:.1f}, {joint.Z:.1f}   by hand {head_joint_by_hand(**READING)[0]:.1f}, {head_joint_by_hand(**READING)[1]:.1f}")
    print("light goes down:", light_goes_down(lamp))
