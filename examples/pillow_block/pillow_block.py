"""Pillow block for a 6204 deep-groove ball bearing (20 x 47 x 14).

Units: mm.  Axes: X = along the base (bolt line), Y = shaft axis, Z = up.
Ground (mounting surface) is the plane Z = 0; shaft centre at Z = 35.

Parts
  MAKE : housing (cast iron / machined steel or aluminium)
  BUY  : 6204 bearing, DIN 472 47 mm internal circlip,
         2 x M10x40 hex bolt (ISO 4017), 2 x M10 washer (ISO 7089)
"""
from itertools import combinations
from math import cos, sin, radians

from build123d import *

# ---------------------------------------------------------------- parameters
SHAFT_Z = 35.0

# Bearing 6204
B_ID, B_OD, B_W = 20.0, 47.0, 14.0
BALL_D, N_BALLS, PITCH_D = 7.938, 8, 33.5
IR_OD, OR_ID = 28.0, 39.0              # simplified ring land diameters

# Housing
BODY_W = 24.0                           # housing width along shaft
BOSS_D = 80.0                           # outside diameter round the bore
PED_W = 72.0                            # pedestal width (X)
BASE_L, BASE_D, BASE_H = 140.0, 38.0, 15.0
BOLT_PITCH = 104.0
BOLT_HOLE_D = 11.0                      # M10 medium clearance (ISO 273)
SHOULDER_D, SHOULDER_T = 42.0, 3.0      # abutment lip (6204 D_a max = 42)

# DIN 472 circlip for 47 mm bore
GROOVE_D, GROOVE_W = 49.5, 1.85
CLIP_T, CLIP_ID = 1.75, 40.0

# Bearing axial position: pushed against the lip at -Y side
Y0 = -BODY_W / 2
BRG_Y0 = Y0 + SHOULDER_T                # bearing face  y = -9
BRG_Y1 = BRG_Y0 + B_W                   # bearing face  y = +5
GROOVE_Y0 = BRG_Y1                      # groove starts at bearing face

# M10 fasteners
WASHER_ID, WASHER_OD, WASHER_T = 10.5, 20.0, 2.0
HEAD_AF, HEAD_K = 16.0, 6.4
BOLT_D, BOLT_L = 10.0, 40.0


def y_cyl(d, y0, y1):
    """Cylinder on the shaft axis from y0 to y1."""
    return Pos(0, y0, SHAFT_Z) * Rot(-90, 0, 0) * Cylinder(
        d / 2, y1 - y0, align=(Align.CENTER, Align.CENTER, Align.MIN))


# ---------------------------------------------------------------- housing
def make_housing():
    base = Box(BASE_L, BASE_D, BASE_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    ped = Box(PED_W, BODY_W, SHAFT_Z, align=(Align.CENTER, Align.CENTER, Align.MIN))
    boss = y_cyl(BOSS_D, Y0, -Y0)
    h = base + ped + boss
    # trim anything below the mounting face (boss radius 40 > centre height 35)
    h -= Box(2 * BASE_L, 2 * BASE_D, 20, align=(Align.CENTER, Align.CENTER, Align.MAX))
    # bore, abutment lip, circlip groove
    h -= y_cyl(SHOULDER_D, Y0 - 1, -Y0 + 1)
    h -= y_cyl(B_OD, BRG_Y0, -Y0 + 1)
    h -= y_cyl(GROOVE_D, GROOVE_Y0, GROOVE_Y0 + GROOVE_W)
    # bolt holes
    for sx in (-1, 1):
        h -= Pos(sx * BOLT_PITCH / 2, 0, 0) * Cylinder(
            BOLT_HOLE_D / 2, BASE_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return h


# ---------------------------------------------------------------- bearing
def make_bearing():
    yc = (BRG_Y0 + BRG_Y1) / 2
    groove_r = BALL_D / 2 + 0.15
    race = Pos(0, yc, SHAFT_Z) * Rot(-90, 0, 0) * Torus(PITCH_D / 2, groove_r)
    inner = y_cyl(IR_OD, BRG_Y0, BRG_Y1) - y_cyl(B_ID, BRG_Y0 - 1, BRG_Y1 + 1) - race
    outer = y_cyl(B_OD, BRG_Y0, BRG_Y1) - y_cyl(OR_ID, BRG_Y0 - 1, BRG_Y1 + 1) - race
    balls = []
    for i in range(N_BALLS):
        a = radians(i * 360 / N_BALLS)
        balls.append(Pos(PITCH_D / 2 * cos(a), yc, SHAFT_Z + PITCH_D / 2 * sin(a))
                     * Sphere(BALL_D / 2))
    return inner, outer, balls


def make_circlip():
    return y_cyl(GROOVE_D, GROOVE_Y0, GROOVE_Y0 + CLIP_T) - y_cyl(
        CLIP_ID, GROOVE_Y0 - 1, GROOVE_Y0 + CLIP_T + 1)


# ---------------------------------------------------------------- fasteners
def make_washer(x):
    return Pos(x, 0, BASE_H) * (
        Cylinder(WASHER_OD / 2, WASHER_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
        - Cylinder(WASHER_ID / 2, WASHER_T, align=(Align.CENTER, Align.CENTER, Align.MIN)))


def make_bolt(x):
    z = BASE_H + WASHER_T                       # underside of head
    head = extrude(RegularPolygon(HEAD_AF / 2, 6, major_radius=False), HEAD_K)
    head = chamfer(head.edges().group_by(Axis.Z)[-1], 0.8)
    shank = Cylinder(BOLT_D / 2, BOLT_L, align=(Align.CENTER, Align.CENTER, Align.MAX))
    return Pos(x, 0, z) * (head + shank)


# ---------------------------------------------------------------- assembly
def colored(shape, label, rgb):
    shape.label = label
    shape.color = Color(*rgb)
    return shape


housing = colored(make_housing(), "housing", (0.25, 0.35, 0.55))
inner, outer, balls = make_bearing()
inner = colored(inner, "bearing_inner_ring", (0.8, 0.8, 0.82))
outer = colored(outer, "bearing_outer_ring", (0.8, 0.8, 0.82))
balls = [colored(b, f"ball_{i+1}", (0.6, 0.6, 0.65)) for i, b in enumerate(balls)]
bearing = Compound(label="bearing_6204", children=[inner, outer, *balls])
circlip = colored(make_circlip(), "circlip_DIN472_47", (0.15, 0.15, 0.15))
washers = [colored(make_washer(s * BOLT_PITCH / 2), f"washer_M10_{n}", (0.7, 0.7, 0.7))
           for n, s in (("L", -1), ("R", 1))]
bolts = [colored(make_bolt(s * BOLT_PITCH / 2), f"bolt_M10x40_{n}", (0.45, 0.45, 0.45))
         for n, s in (("L", -1), ("R", 1))]

assembly = Compound(label="pillow_block_6204",
                    children=[housing, bearing, circlip, *washers, *bolts])

# ---------------------------------------------------------------- checks
parts = [housing, inner, outer, *balls, circlip, *washers, *bolts]
for p in parts:
    assert p.is_valid, f"{p.label} invalid"

print(f"{'part':24s} {'volume mm3':>12s}")
for p in parts:
    print(f"{p.label:24s} {p.volume:12.1f}")

print("\nOverlap check (intersection volume between every pair):")
clashes = 0
for a, b in combinations(parts, 2):
    common = a & b
    v = common.volume if common else 0.0
    if v > 1e-3:
        clashes += 1
        print(f"  CLASH {a.label} x {b.label}: {v:.3f} mm3")
print(f"  {len(parts)} solids, {len(parts)*(len(parts)-1)//2} pairs, {clashes} clashes")

# key dimensions
bb = housing.bounding_box()
print(f"\nHousing envelope: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, "
      f"min Z = {bb.min.Z:.2f}")
print(f"Bearing axis Z = {inner.center(CenterOf.BOUNDING_BOX).Z:.2f}")

export_step(assembly, "pillow_block.step")
print("Wrote pillow_block.step")

back = import_step("pillow_block.step")
print(f"Re-imported STEP: {len(back.solids())} solids, labels: "
      f"{sorted({s.label for s in back.descendants if s.label})}")
