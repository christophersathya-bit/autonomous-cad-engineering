"""A drawer knob: draw half of the outline, turn it once around the axis, then cut the screw hole (build123d).
All sizes are in millimeters. Diameters are given as diameters: the code halves them in one place."""
import math

from build123d import *

FOOT_D, FOOT_H = 16, 4            # touches the drawer
NECK_D, NECK_H = 12, 8            # room for the fingers
HEAD_D, HEAD_H, ROUND = 30, 13, 2
SCREW_D, SCREW_DEPTH = 3.3, 15    # to cut an M4 thread


def make_knob():
    foot, neck, head = FOOT_D / 2, NECK_D / 2, HEAD_D / 2
    z1 = FOOT_H; z2 = z1 + NECK_H; z3 = z2 + HEAD_H
    half = Polyline((0, 0), (foot, 0), (foot, z1), (neck, z1), (neck, z2), (head, z2), (head, z3), (0, z3), close=True)
    knob = revolve(Plane.XZ * make_face(half), axis=Axis.Z)
    knob = fillet(knob.edges().group_by(Axis.Z)[-1], ROUND)               # the top edge
    return knob - Pos(0, 0, SCREW_DEPTH / 2) * Cylinder(SCREW_D / 2, SCREW_DEPTH)


def volume_by_hand():
    rod = lambda d, h: math.pi / 4 * d * d * h
    sliver = (1 - math.pi / 4) * ROUND**2                                  # area that the rounding removes
    distance = HEAD_D / 2 - ROUND * (10 - 3 * math.pi) / (12 - 3 * math.pi)  # its distance from the axis
    return rod(FOOT_D, FOOT_H) + rod(NECK_D, NECK_H) + rod(HEAD_D, HEAD_H) - 2 * math.pi * distance * sliver - rod(SCREW_D, SCREW_DEPTH)


if __name__ == "__main__":
    knob = make_knob()
    export_step(knob, "drawer_knob.step"); export_stl(knob, "drawer_knob.stl")
    size = knob.bounding_box().size
    print("solids", len(knob.solids()), "(must be 1)")
    print("width", round(size.X, 3), " height", round(size.Z, 3))
    print("volume", round(knob.volume, 2), "mm3, by hand", round(volume_by_hand(), 2))
    print("material left above the screw hole:", FOOT_H + NECK_H + HEAD_H - SCREW_DEPTH, "mm")
