"""A caster wheel with an exploded view and an automatic parts list, and a wheel that still turns when the nut is tight (build123d).
Without the tube, the nut clamps the wheel: no part overlaps, and still nothing can turn. All sizes are in millimeters.   Run:  python caster_wheel.py"""
import csv
from collections import Counter

from build123d import *

WIDE, THICK, TUBE_EXTRA = 75, 24, 0.5                            # the tube is half a millimeter longer than the wheel is thick
STEEL, PLASTIC = 7.85, 1.20                                      # g/cm3
X_AXIS, FROM = Rot(0, 90, 0), (Align.CENTER, Align.CENTER, Align.MIN)


def rod(d, length, hole=0):
    part = Cylinder(d / 2, length, align=FROM)
    return X_AXIS * (part - Cylinder(hole / 2, length, align=FROM) if hole else part)


def make_caster(with_tube=True):
    """[(name, density, part, way out in the exploded view)]"""
    gap = TUBE_EXTRA / 2 if with_tube else 0; bore = 12.4 if with_tube else 8.5
    x1 = THICK / 2 + gap; x2 = x1 + 1.6; x3 = x2 + 3                # washer, side plate, outside
    wheel = X_AXIS * (fillet(Cylinder(WIDE / 2, THICK).edges(), 4) - Cylinder(bore / 2, THICK))
    plate = rod(40, 3) + Box(3, 40, 42.5, align=(Align.MIN, Align.CENTER, Align.MIN)) - rod(8.5, 3)
    top = fillet(Box(60, 80, 4, align=FROM).edges().filter_by(Axis.Z), 5) - GridLocations(46, 60, 2, 2) * Cylinder(4.5, 4, align=FROM)
    hexagon = lambda h: X_AXIS * extrude(RegularPolygon(6.5, 6, major_radius=False), h)
    parts = [("wheel", PLASTIC, wheel, (0, 0, 0))]
    if with_tube:
        parts.append(("tube 12 x 8.4 x 24.5", STEEL, Pos(-x1, 0, 0) * rod(12, 2 * x1, 8.4), (22, 0, 0)))
    parts += [("washer M8", STEEL, Pos(-x2, 0, 0) * rod(16, 1.6, 8.4), (-20, 0, 0)), ("washer M8", STEEL, Pos(x1, 0, 0) * rod(16, 1.6, 8.4), (30, 0, 0)),
              ("side plate", STEEL, Pos(-x3, 0, 0) * plate, (-40, 0, 0)), ("side plate", STEEL, Pos(x2, 0, 0) * plate, (48, 0, 0)),
              ("top plate", STEEL, Pos(0, 0, 42.5) * top, (0, 0, 50)), ("bolt M8 x 45", STEEL, Pos(-x3, 0, 0) * (rod(8, 45) + Pos(-5.3, 0, 0) * hexagon(5.3)), (-80, 0, 0)),
              ("nut M8", STEEL, Pos(x3, 0, 0) * (hexagon(6.8) - rod(8, 6.8)), (80, 0, 0))]
    return parts


def parts_list(parts):
    """(name, quantity, mass in g of all of them)"""
    count = Counter(name for name, *_ in parts)
    return [(name, n, round(sum(d * p.volume / 1000 for m, d, p, _ in parts if m == name), 1)) for name, n in count.items()]


def wheel_can_turn(parts):
    """there must be air between the wheel and every washer, also when the nut is tight"""
    wheel = parts[0][2]
    return min(wheel.distance_to(p) for name, _, p, _ in parts if name.startswith("washer")) > .1


if __name__ == "__main__":
    parts = make_caster()
    export_step(Compound(children=[p for _, _, p, _ in parts]), "caster_wheel.step")
    export_step(Compound(children=[Pos(*way) * p for _, _, p, way in parts]), "caster_wheel_exploded.step")
    with open("parts.csv", "w", newline="") as f:
        csv.writer(f).writerows([("name", "quantity", "mass in g"), *parts_list(parts)])
    for row in parts_list(parts):
        print("%-22s %d   %6.1f g" % row)
    print("turns without the tube:", wheel_can_turn(make_caster(False)), "  with the tube:", wheel_can_turn(parts))
