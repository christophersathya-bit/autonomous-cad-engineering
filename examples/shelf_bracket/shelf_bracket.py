"""A shelf bracket with one rounded edge: the inside corner, where the load bends the metal (build123d).
The edge is found by what it is (position and direction), never by its number. All sizes are in millimeters."""
import math

from build123d import *

ARM, LEG, WIDTH, THICK = 100, 70, 30, 6   # the arm carries the shelf, the leg is screwed to the wall
INSIDE_ROUND, SCREW_D = 10, 5


def sharp_bracket(holes=True):
    low = (Align.MIN, Align.CENTER, Align.MIN)
    part = Box(ARM, WIDTH, THICK, align=low) + Box(THICK, WIDTH, LEG, align=low)
    if holes:
        for x in (45, 80): part -= Pos(x, 0, THICK / 2) * Cylinder(SCREW_D / 2, 2 * THICK)
        for z in (30, 55): part -= Pos(THICK / 2, 0, z) * Rotation(0, 90, 0) * Cylinder(SCREW_D / 2, 2 * THICK)
    return part


def inside_edge(part):
    """the edge along Y that lies in the corner between arm and leg"""
    found = [e for e in part.edges().filter_by(Axis.Y) if (e.center() - Vector(THICK, 0, THICK)).length < 1e-6]
    assert len(found) == 1, f"expected 1 edge, found {len(found)}"
    return found[0]


def make_bracket():
    part = sharp_bracket()
    return fillet(inside_edge(part), INSIDE_ROUND)


def edge_number(part):
    """place of the inside edge in the list: it changes with the model, so do not rely on it"""
    e0 = inside_edge(part).center()
    return next(i for i, e in enumerate(part.edges()) if (e.center() - e0).length < 1e-6)


if __name__ == "__main__":
    sharp, bracket = sharp_bracket(), make_bracket()
    export_step(bracket, "shelf_bracket.step"); export_stl(bracket, "shelf_bracket.stl")
    print("solids", len(bracket.solids()), "(must be 1)")
    print("number of the inside edge without holes", edge_number(sharp_bracket(False)), "and with holes", edge_number(sharp))
    print("material added by the rounding", round(bracket.volume - sharp.volume, 3), "mm3, by hand", round((1 - math.pi / 4) * INSIDE_ROUND**2 * WIDTH, 3))
