"""Motorised linear stage, 150 mm travel, 2 kg flat load.

Units: mm.  X = travel axis, Z = up.  Rails and lead screw share axis height Z_AX.
Bought parts (LM8UU, rails, lead screw, T8 nut, 608 bearing, coupling, NEMA 17)
are simple shapes.

Run:  python stage.py [carriage_x]   (carriage_x in -75..75, default 0)
Writes stage.step and runs interference checks at both travel ends.
"""
import sys
from build123d import Box, Cylinder, Pos, Rot, Compound, Color, export_step

# ---------------------------------------------------------------- parameters
TRAVEL = 150.0
Z_AX = 30.0                 # rail / screw axis height above ground
RAIL_Y = 30.0               # rails at y = +/-RAIL_Y
RAIL_D = 8.0
LM_ID, LM_OD, LM_L = 8.0, 15.0, 24.0
SCREW_D, SCREW_LEAD = 8.0, 8.0

# NEMA 17
NEMA_W, NEMA_L = 42.3, 40.0
NEMA_HOLE = 31.0
NEMA_PILOT_D, NEMA_PILOT_H = 22.0, 2.0
NEMA_SHAFT_D, NEMA_SHAFT_L = 5.0, 24.0   # shaft length from mounting face

# carriage
CAR_L, CAR_W = 60.0, 90.0
CAR_Z0, CAR_Z1 = 18.0, 56.0          # flat top at 56, above the end blocks
LM_POS = (-15.0, 15.0)               # bearing centres along X, two per rail

# T8 flanged nut
NUT_FL_D, NUT_FL_T = 22.0, 3.5
NUT_BODY_D, NUT_L = 10.2, 15.0

# frame
BASE_T = 8.0
BASE_W = 100.0
BLK_W = 90.0
BLK_TOP = 52.0
INNER = 112.0                        # inner faces of end blocks at x = +/-INNER
IDLER_T = 20.0
MOTOR_BLK_T = 40.0                   # long enough to house the coupling
RAIL_SOCKET = 15.0                   # blind depth of rails in blocks

# 608 bearing, coupling
BRG_ID, BRG_OD, BRG_W = 8.0, 22.0, 7.0
CPL_D, CPL_L = 19.0, 25.0

X_IDLER_OUT = -INNER - IDLER_T       # -132
X_MOTOR_OUT = INNER + MOTOR_BLK_T    # 152 (motor mounting face)


# ---------------------------------------------------------------- helpers
def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def cyl_x(d, x0, x1, y=0.0, z=Z_AX):
    """Cylinder along X from x0 to x1."""
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(d / 2, x1 - x0)


def cyl_z(d, z0, z1, x, y):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


# ---------------------------------------------------------------- frame
def make_base():
    b = box(X_IDLER_OUT, X_MOTOR_OUT, -BASE_W / 2, BASE_W / 2, 0, BASE_T)
    # M5 clearance holes for fixing the stage down (4 corners)
    for x in (X_IDLER_OUT + 40, X_MOTOR_OUT - 45):
        for y in (-42, 42):
            b -= cyl_z(5.5, -1, BASE_T + 1, x, y)
    # M5 clearance holes for end-block screws from below
    for xc in (X_IDLER_OUT + IDLER_T / 2, INNER + MOTOR_BLK_T / 2):
        for y in (-36, 36):
            b -= cyl_z(5.5, -1, BASE_T + 1, xc, y)
    return b


def block_common(x0, x1, rail_face_x):
    b = box(x0, x1, -BLK_W / 2, BLK_W / 2, BASE_T, BLK_TOP)
    # blind rail sockets from the inner face, going outward into the block
    for y in (-RAIL_Y, RAIL_Y):
        if rail_face_x > 0:   # motor block: inner face is its -X face
            b -= cyl_x(RAIL_D, rail_face_x - 1, rail_face_x + RAIL_SOCKET, y)
        else:                 # idler block: inner face is its +X face
            b -= cyl_x(RAIL_D, rail_face_x - RAIL_SOCKET, rail_face_x + 1, y)
        # M3 grub screw clamping the rail, from the top
        xm = rail_face_x + RAIL_SOCKET / 2 if rail_face_x > 0 else rail_face_x - RAIL_SOCKET / 2
        b -= cyl_z(2.5, Z_AX, BLK_TOP + 1, xm, y)
    # M5 tapped holes (tap drill 4.2) from below for base screws
    xc = (x0 + x1) / 2
    for y in (-36, 36):
        b -= cyl_z(4.2, BASE_T - 1, BASE_T + 12, xc, y)
    return b


def make_idler_block():
    x0, x1 = X_IDLER_OUT, -INNER
    b = block_common(x0, x1, rail_face_x=-INNER)
    # 608 bearing pocket on the inner face + screw clearance through
    b -= cyl_x(BRG_OD, x1 - BRG_W, x1 + 1)
    b -= cyl_x(SCREW_D + 2, x0 - 1, x1)
    return b


def make_motor_block():
    x0, x1 = INNER, X_MOTOR_OUT
    b = block_common(x0, x1, rail_face_x=INNER)
    # coupling clearance bore through
    b -= cyl_x(CPL_D + 2, x0 - 1, x1 + 1)
    # pilot recess for NEMA centring boss on the outer face
    b -= cyl_x(NEMA_PILOT_D + 0.2, x1 - NEMA_PILOT_H - 0.5, x1 + 1)
    # M3 motor screws: clearance through + head counterbore from inside
    for dy in (-NEMA_HOLE / 2, NEMA_HOLE / 2):
        for dz in (-NEMA_HOLE / 2, NEMA_HOLE / 2):
            b -= cyl_x(3.4, x0 - 1, x1 + 1, dy, Z_AX + dz)
            b -= cyl_x(6.5, x0 - 1, x1 - 8, dy, Z_AX + dz)
    return b


# ---------------------------------------------------------------- carriage
def make_carriage(xc):
    x0, x1 = xc - CAR_L / 2, xc + CAR_L / 2
    c = box(x0, x1, -CAR_W / 2, CAR_W / 2, CAR_Z0, CAR_Z1)
    # LM8UU bores through (press fit Ø15)
    for y in (-RAIL_Y, RAIL_Y):
        c -= cyl_x(LM_OD, x0 - 1, x1 + 1, y)
    # lead screw clearance + nut body bore from +X face
    c -= cyl_x(SCREW_D + 3, x0 - 1, x1 + 1)
    c -= cyl_x(NUT_BODY_D + 0.3, x1 - (NUT_L - NUT_FL_T) - 0.5, x1 + 1)
    # M3 tapped holes for nut flange (16 PCD)
    for dy, dz in ((8, 0), (-8, 0), (0, 8), (0, -8)):
        c -= cyl_x(2.5, x1 - 8, x1 + 1, dy, Z_AX + dz)
    # lightening pocket from below between the bearings, clear of screw
    c -= box(x0 + 6, x1 - 6, -RAIL_Y + 12, -8, CAR_Z0 - 1, Z_AX + 4)
    c -= box(x0 + 6, x1 - 6, 8, RAIL_Y - 12, CAR_Z0 - 1, Z_AX + 4)
    # M4 tapped holes (tap drill 3.3) on top for the load, 40 x 70 pattern
    for dx in (-20, 20):
        for y in (-35, 0, 35):
            c -= cyl_z(3.3, CAR_Z1 - 10, CAR_Z1 + 1, xc + dx, y)
    return c


def make_bearings(xc):
    parts = []
    for y in (-RAIL_Y, RAIL_Y):
        for dx in LM_POS:
            b = cyl_x(LM_OD, xc + dx - LM_L / 2, xc + dx + LM_L / 2, y)
            b -= cyl_x(LM_ID, xc + dx - LM_L / 2 - 1, xc + dx + LM_L / 2 + 1, y)
            parts.append(b)
    return parts


def make_nut(xc):
    xf = xc + CAR_L / 2
    n = cyl_x(NUT_FL_D, xf, xf + NUT_FL_T)
    n += cyl_x(NUT_BODY_D, xf - (NUT_L - NUT_FL_T), xf)
    n -= cyl_x(SCREW_D, xf - NUT_L - 1, xf + NUT_FL_T + 1)
    return n


# ---------------------------------------------------------------- bought parts
def make_rails():
    x0, x1 = -INNER - RAIL_SOCKET, INNER + RAIL_SOCKET
    return [cyl_x(RAIL_D, x0, x1, y) for y in (-RAIL_Y, RAIL_Y)]


SCREW_X0 = X_IDLER_OUT + 6           # sticks out of 608 for a lock collar
# coupling placed so the motor shaft tip sits at its mid-length
CPL_X0 = X_MOTOR_OUT - NEMA_SHAFT_L - CPL_L / 2
SCREW_X1 = CPL_X0 + CPL_L / 2 - 0.5  # screw end 0.5 short of shaft tip


def make_screw():
    return cyl_x(SCREW_D, SCREW_X0, SCREW_X1)


def make_608():
    x1 = -INNER
    b = cyl_x(BRG_OD, x1 - BRG_W, x1)
    b -= cyl_x(BRG_ID, x1 - BRG_W - 1, x1 + 1)
    return b


def make_coupling():
    c = cyl_x(CPL_D, CPL_X0, CPL_X0 + CPL_L)
    c -= cyl_x(SCREW_D, CPL_X0 - 1, CPL_X0 + CPL_L / 2)
    c -= cyl_x(NEMA_SHAFT_D, CPL_X0 + CPL_L / 2, CPL_X0 + CPL_L + 1)
    return c


def make_motor():
    xf = X_MOTOR_OUT
    m = box(xf, xf + NEMA_L, -NEMA_W / 2, NEMA_W / 2, Z_AX - NEMA_W / 2, Z_AX + NEMA_W / 2)
    m += cyl_x(NEMA_PILOT_D, xf - NEMA_PILOT_H, xf)
    m += cyl_x(NEMA_SHAFT_D, xf - NEMA_SHAFT_L, xf - NEMA_PILOT_H)
    return m


# ---------------------------------------------------------------- assembly
def build(carriage_x=0.0):
    assert abs(carriage_x) <= TRAVEL / 2 + 1e-9
    parts = {
        "base": (make_base(), Color(0.6, 0.6, 0.65)),
        "idler_block": (make_idler_block(), Color(0.7, 0.7, 0.75)),
        "motor_block": (make_motor_block(), Color(0.7, 0.7, 0.75)),
        "carriage": (make_carriage(carriage_x), Color(0.3, 0.5, 0.8)),
        "nut": (make_nut(carriage_x), Color(0.8, 0.6, 0.2)),
        "screw": (make_screw(), Color(0.5, 0.5, 0.5)),
        "bearing_608": (make_608(), Color(0.2, 0.2, 0.2)),
        "coupling": (make_coupling(), Color(0.85, 0.85, 0.85)),
        "motor": (make_motor(), Color(0.15, 0.15, 0.15)),
    }
    for i, r in enumerate(make_rails()):
        parts[f"rail_{i}"] = (r, Color(0.8, 0.8, 0.8))
    for i, b in enumerate(make_bearings(carriage_x)):
        parts[f"lm8uu_{i}"] = (b, Color(0.25, 0.25, 0.25))
    return parts


def to_compound(parts):
    children = []
    for name, (shape, color) in parts.items():
        shape.label, shape.color = name, color
        children.append(shape)
    return Compound(label="linear_stage", children=children)


def interference(parts, tol=1e-3):
    """Return (a, b, volume) for every pair of parts that overlap."""
    names = list(parts)
    hits = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            sa, sb = parts[a][0], parts[b][0]
            common = sa & sb
            v = common.volume if common is not None else 0.0
            if v > tol:
                hits.append((a, b, v))
    return hits


if __name__ == "__main__":
    xc = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0

    for pos in (-TRAVEL / 2, TRAVEL / 2):
        hits = interference(build(pos))
        print(f"carriage at {pos:+.0f}: " + ("no interference" if not hits else str(hits)))

    parts = build(xc)
    export_step(to_compound(parts), "stage.step")

    # summary
    car = parts["carriage"][0]
    mass_car = car.volume * 2.7e-6  # aluminium, kg
    rev = TRAVEL / SCREW_LEAD
    print(f"carriage mass ~{mass_car:.2f} kg (Al), moving mass ~{mass_car + 2.0 + 0.1:.2f} kg with load")
    print(f"full travel = {rev:.2f} screw turns; at 200 step/rev full-step: {SCREW_LEAD/200*1000:.0f} um/step")
    bb = to_compound(parts).bounding_box()
    print(f"overall envelope: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm")
    print("wrote stage.step")
