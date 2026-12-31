"""Small 3D-printable bench vise (build123d). All dimensions in millimeters.

Axes: X = screw / clamping direction, Y = jaw width, Z = up (base bottom at Z=0).
Printed parts : fixed body (base + fixed jaw + rear screw block), sliding jaw.
Bought parts  : one M8 threaded rod, one M8 hex nut (modelled plain, no thread).
"""

from build123d import (
    Align, Box, Compound, Cylinder, Plane, Pos, RegularPolygon, Rot,
    export_step, export_stl, extrude,
)

# ---------------------------------------------------------------- parameters
JAW_OPENING = 25.0          # named jaw position: gap between jaw faces, 0..50
OPENING_MIN, OPENING_MAX = 0.0, 50.0

JAW_W = 60.0                # jaw width (Y)
JAW_H = 25.0                # jaw height above base top (Z)
JAW_T = 15.0                # jaw thickness (X), fixed and sliding

BASE_T = 10.0               # base plate thickness
EAR_W = 90.0                # base width at the mounting ears
EAR_L = 30.0                # ear length along X

REAR_T = 15.0               # rear screw block thickness (X)
REAR_W = 36.0               # rear screw block width (Y)
REAR_GAP = 5.0              # space between sliding jaw (fully open) and rear block

GUIDE_W = 24.0              # channel width in base
GUIDE_D = 6.0               # channel depth in base
GUIDE_CLEARANCE = 0.3       # free space of sliding-jaw key in its guide

# M8 hardware (bought)
ROD_D = 8.0
ROD_CLEAR_D = 8.5           # clearance hole for the rod
ROD_LEN = 130.0
NUT_AF = 13.0               # M8 nut across flats
NUT_T = 6.5                 # M8 nut thickness
NUT_POCKET_CLEAR = 0.3      # extra room around the nut in its pocket
TIP_POCKET_DEPTH = 5.0      # rod-tip centring hole in the sliding jaw

# table mounting screws
MOUNT_HOLE_D = 5.5
MOUNT_CB_D = 10.0
MOUNT_CB_DEPTH = 4.0

# --------------------------------------------------------------- derived values
BASE_TOP = BASE_T
SCREW_Z = BASE_TOP + JAW_H / 2                     # screw axis height
FIXED_FACE_X = JAW_T                               # clamping face of fixed jaw
REAR_X0 = FIXED_FACE_X + OPENING_MAX + JAW_T + REAR_GAP
BASE_L = REAR_X0 + REAR_T
MOUNT_X = BASE_L / 2
MOUNT_Y = (JAW_W / 2 + EAR_W / 2) / 2              # middle of each ear


def _check_opening(opening: float) -> None:
    if not OPENING_MIN <= opening <= OPENING_MAX:
        raise ValueError(f"jaw opening {opening} outside {OPENING_MIN}..{OPENING_MAX}")


def x_cylinder(d: float, length: float, x0: float, z: float = SCREW_Z):
    """Cylinder along +X starting at x0, on the screw axis."""
    return Pos(x0, 0, z) * Rot(0, 90, 0) * Cylinder(
        d / 2, length, align=(Align.CENTER, Align.CENTER, Align.MIN))


def hex_prism_x(af: float, length: float, x0: float, z: float = SCREW_Z):
    """Hex prism along +X, flats facing +-Y (corners up/down)."""
    r = af / 2 / 0.8660254037844386                # circumradius from across-flats
    plane = Plane(origin=(x0, 0, z), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return extrude(plane * RegularPolygon(r, 6, rotation=30), length)


# ------------------------------------------------------------------ fixed body
def make_fixed_body():
    base = Box(BASE_L, JAW_W, BASE_T, align=(Align.MIN, Align.CENTER, Align.MIN))
    ears = Pos(MOUNT_X, 0, 0) * Box(EAR_L, EAR_W, BASE_T,
                                    align=(Align.CENTER, Align.CENTER, Align.MIN))
    fixed_jaw = Pos(0, 0, BASE_TOP) * Box(
        JAW_T, JAW_W, JAW_H, align=(Align.MIN, Align.CENTER, Align.MIN))
    rear = Pos(REAR_X0, 0, BASE_TOP) * Box(
        REAR_T, REAR_W, JAW_H, align=(Align.MIN, Align.CENTER, Align.MIN))
    body = base + ears + fixed_jaw + rear

    # guide channel between fixed jaw and rear block
    body -= Pos(FIXED_FACE_X, 0, BASE_TOP - GUIDE_D) * Box(
        REAR_X0 - FIXED_FACE_X, GUIDE_W, GUIDE_D + 0.01,
        align=(Align.MIN, Align.CENTER, Align.MIN))

    # rod clearance hole through rear block
    body -= x_cylinder(ROD_CLEAR_D, REAR_T + 2, REAR_X0 - 1)

    # nut pocket: hex trap in the middle of the rear block, open to the top
    pocket_af = NUT_AF + 2 * NUT_POCKET_CLEAR
    pocket_len = NUT_T + 2 * NUT_POCKET_CLEAR
    pocket_x0 = REAR_X0 + (REAR_T - pocket_len) / 2
    body -= hex_prism_x(pocket_af, pocket_len, pocket_x0)
    body -= Pos(pocket_x0, 0, SCREW_Z) * Box(
        pocket_len, pocket_af, BASE_TOP + JAW_H - SCREW_Z + 1,
        align=(Align.MIN, Align.CENTER, Align.MIN))

    # two counterbored table-mounting holes in the ears
    for y in (-MOUNT_Y, MOUNT_Y):
        body -= Pos(MOUNT_X, y, -1) * Cylinder(
            MOUNT_HOLE_D / 2, BASE_T + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        body -= Pos(MOUNT_X, y, BASE_T - MOUNT_CB_DEPTH) * Cylinder(
            MOUNT_CB_D / 2, MOUNT_CB_DEPTH + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return body


# ----------------------------------------------------------------- sliding jaw
def make_sliding_jaw(opening: float | None = None):
    opening = JAW_OPENING if opening is None else opening
    _check_opening(opening)
    x0 = FIXED_FACE_X + opening
    jaw = Pos(x0, 0, BASE_TOP) * Box(
        JAW_T, JAW_W, JAW_H, align=(Align.MIN, Align.CENTER, Align.MIN))
    key_w = GUIDE_W - 2 * GUIDE_CLEARANCE
    key_h = GUIDE_D - GUIDE_CLEARANCE
    key = Pos(x0, 0, BASE_TOP - key_h) * Box(
        JAW_T, key_w, key_h + 0.01, align=(Align.MIN, Align.CENTER, Align.MIN))
    jaw += key
    # centring pocket for the rod tip on the back face
    jaw -= x_cylinder(ROD_CLEAR_D, TIP_POCKET_DEPTH + 1, x0 + JAW_T - TIP_POCKET_DEPTH)
    return jaw


# --------------------------------------------------------------- bought parts
def make_rod(opening: float | None = None):
    opening = JAW_OPENING if opening is None else opening
    _check_opening(opening)
    tip_x = FIXED_FACE_X + opening + JAW_T - TIP_POCKET_DEPTH
    return x_cylinder(ROD_D, ROD_LEN, tip_x)


def make_nut():
    x0 = REAR_X0 + (REAR_T - NUT_T) / 2
    return hex_prism_x(NUT_AF, NUT_T, x0) - x_cylinder(ROD_D, NUT_T + 2, x0 - 1)


def make_assembly(opening: float | None = None) -> Compound:
    """All four parts placed for the given jaw opening, labelled for STEP."""
    parts = [make_fixed_body(), make_sliding_jaw(opening), make_rod(opening), make_nut()]
    for part, name in zip(parts, ("fixed_body", "sliding_jaw", "m8_rod", "m8_nut")):
        part.label = name
    return Compound(children=parts, label="bench_vise")


def write_parts_csv(fixed_body, sliding_jaw, path: str = "parts.csv") -> None:
    """Bill of materials: printed parts with measured size/volume, bought parts with spec."""
    import csv

    def size(shape) -> str:
        s = shape.bounding_box().size
        return f"{s.X:.1f} x {s.Y:.1f} x {s.Z:.1f}"

    pla = 1.24  # g/cm3, solid; real mass depends on infill
    rows = [
        ("1", "fixed_body", 1, "print", "fixed_body.stl", "PLA/PETG", size(fixed_body),
         f"{fixed_body.volume / 1000:.1f}", f"{fixed_body.volume / 1000 * pla:.0f}",
         "print base-down; drop nut into top pocket"),
        ("2", "sliding_jaw", 1, "print", "sliding_jaw.stl", "PLA/PETG", size(sliding_jaw),
         f"{sliding_jaw.volume / 1000:.1f}", f"{sliding_jaw.volume / 1000 * pla:.0f}",
         f"print clamping face down; key has {GUIDE_CLEARANCE} free space in guide"),
        ("3", "threaded_rod", 1, "buy", f"M8 threaded rod, length {ROD_LEN:.0f}", "steel",
         f"D{ROD_D:.0f} x {ROD_LEN:.0f}", "", "", "cut to length; deburr the tip"),
        ("4", "hex_nut", 1, "buy", "M8 hex nut (ISO 4032)", "steel",
         f"AF {NUT_AF:.0f} x {NUT_T}", "", "", "sits in hex pocket of rear block"),
        ("5", "mounting_screw", 2, "buy",
         f"table screw, shank <= {MOUNT_HOLE_D - 0.5:.0f}, head <= D{MOUNT_CB_D - 0.5:.1f}",
         "steel", "e.g. 5 x 20 wood screw or M5 x 20 + nut", "", "",
         f"through the two D{MOUNT_HOLE_D} counterbored holes"),
    ]
    header = ("item", "part", "qty", "make_or_buy", "spec_or_file", "material",
              "size_mm", "volume_cm3", "mass_g_solid", "notes")
    with open(path, "w", newline="") as fh:
        csv.writer(fh).writerows([header, *rows])


# ---------------------------------------------------------------------- checks
def _overlap(a, b) -> float:
    inter = a & b
    return inter.volume if inter is not None else 0.0


def check(fixed) -> None:
    nut = make_nut()
    assert _overlap(fixed, nut) < 1e-3, "nut collides with fixed body"
    for opening in (OPENING_MIN, (OPENING_MIN + OPENING_MAX) / 2, OPENING_MAX):
        jaw, rod = make_sliding_jaw(opening), make_rod(opening)
        assert _overlap(fixed, jaw) < 1e-3, f"jaw collides with body at {opening}"
        assert _overlap(fixed, rod) < 1e-3, f"rod collides with body at {opening}"
        assert _overlap(jaw, rod) < 1e-3, f"rod collides with jaw at {opening}"
        assert _overlap(nut, rod) < 1e-3, f"rod collides with nut at {opening}"
        assert rod.bounding_box().max.X > BASE_L + 20, "rod too short to turn"
    print("checks passed at openings 0 / 25 / 50")


# ------------------------------------------------------------------------ main
if __name__ == "__main__":
    fixed_body = make_fixed_body()
    sliding_jaw = make_sliding_jaw(JAW_OPENING)
    rod, nut = make_rod(JAW_OPENING), make_nut()

    check(fixed_body)

    bb = fixed_body.bounding_box()
    print(f"fixed body : {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, "
          f"{fixed_body.volume / 1000:.1f} cm3")
    bb = sliding_jaw.bounding_box()
    print(f"sliding jaw: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, "
          f"{sliding_jaw.volume / 1000:.1f} cm3")
    print(f"jaw opening: {JAW_OPENING} mm, M8 rod length {ROD_LEN} mm")

    export_stl(fixed_body, "fixed_body.stl")
    export_stl(sliding_jaw, "sliding_jaw.stl")
    export_step(make_assembly(JAW_OPENING), "vise_assembly.step")
    export_step(make_assembly(OPENING_MIN), "vise_closed.step")
    export_step(make_assembly(OPENING_MAX), "vise_open.step")
    write_parts_csv(fixed_body, sliding_jaw, "parts.csv")
    print("wrote fixed_body.stl, sliding_jaw.stl, vise_assembly.step, "
          "vise_closed.step, vise_open.step, parts.csv")
