"""Quick-release clamp for a 25 mm tube: two hinged halves, a lever with a cam, and a thumb nut that makes the force (build123d).
The first version (quick_clamp_first.step) could not hold anything: read plan_first.md and review.md. All sizes are in millimeters.
Turn the nut past the point where everything touches, then close the lever.   Run:  python quick_clamp.py"""
from __future__ import annotations

import math

from build123d import (
    Axis,
    Box,
    Compound,
    Cylinder,
    Part,
    Pos,
    Rot,
    export_step,
)

# --------------------------------------------------------------------------
# Parameters
# --------------------------------------------------------------------------
TUBE_D = 25.0
TUBE_TOL = 0.2
BORE_D = 25.4
RING_OD = 35.0
RING_W = 12.0
SPLIT_GAP = 0.4
EAR_GAP = 2.0
EAR_X = (13.0, 31.0)
EAR_T = 6.0
ROD_X = 25.0
EAR_HOLE_D = 4.4
HINGE_X = -22.0
KNUCKLE_OD = 8.0
PIN_D = 3.0
PIN_HOLE_D = 3.3  # running clearance hole (B knuckle, tie-rod eye)
PRESS_HOLE_D = PIN_D  # press-fit hole, modelled line-to-line (A knuckles, lever cheeks)
KNUCKLE_GAP = 0.2
ROD_D = 4.0  # M4 threaded rod (thread not modelled)
NUT_D, NUT_T = 10.0, 4.0  # thumb nut under ear B
THREAD_RESERVE = 3.0  # rod length below the nut at the snug setting
EYE_OD, EYE_T = 7.0, 4.6
CAM_R = 6.0
CAM_E = 1.5
OVERCENTRE = 15.0  # closed angle minus cam-peak angle
CHEEK_T = 3.0
SLOT_W = 5.2
HANDLE_L = 55.0
HANDLE_T = 5.0
HANDLE_W = 2 * CHEEK_T + SLOT_W  # 11.2
EAR_FILLET = 1.0
SQUEEZE = 0.2  # elastic ear closure after tube contact (demo assumption, no FEA)

# Derived values
Z0, Z1 = -RING_W / 2, RING_W / 2  # ring z-range [-6, 6]
HALF_SPLIT = SPLIT_GAP / 2  # 0.2
HALF_EAR_GAP = EAR_GAP / 2  # 1.0
EAR_TOP = HALF_EAR_GAP + EAR_T  # 7.0
PIVOT = (ROD_X, EAR_TOP + CAM_R + CAM_E * math.cos(math.radians(OVERCENTRE)))

# Closed angle: the handle underside (HANDLE_T/2 below the lever axis) lands
# tangent on the ring OD. Solve  Px*sin(t) - Py*cos(t) = R_ring + HANDLE_T/2.
_P = math.hypot(*PIVOT)
_BETA = math.degrees(math.atan2(PIVOT[1], PIVOT[0]))
_STOP_D = RING_OD / 2 + HANDLE_T / 2
LEVER_CLOSED = _BETA + 180.0 - math.degrees(math.asin(_STOP_D / _P))  # ~166.2
STOP_T = math.sqrt(_P**2 - _STOP_D**2)  # stop contact, distance along the handle
LEVER_OPEN = LEVER_CLOSED - 180.0
CAM_PEAK = LEVER_CLOSED - OVERCENTRE
CAM_LOCAL_ANGLE = -90.0 - CAM_PEAK  # cam offset angle relative to the handle axis

CHEEK_GAP = SLOT_W / 2  # 2.6: inner face of each cheek
CHEEK_OUT = CHEEK_GAP + CHEEK_T  # 5.6
SLOT_R = CAM_R + CAM_E  # slot radius around the pivot (covers the whole cheek)
BRIDGE_X = (3.5, SLOT_R)
WEB_X = (HINGE_X, -15.0)
WEB_Y = 4.0
B_KNUCKLE_HALF = 2.0  # B knuckle z in [-2, 2]
NUT_Y = (-EAR_TOP - NUT_T, -EAR_TOP)  # [-11, -7]
ROD_END_Y = NUT_Y[0] - THREAD_RESERVE  # -14

# Preload budget. Rigid-hinge estimate: a closure c at the rod
# moves the bottom of half B's bore inward by c * K_BORE.
K_BORE = abs(HINGE_X) / (ROD_X - HINGE_X)  # 22 / 47


def closure_needed(tube_d: float) -> float:
    """Ear closure (nut advance past snug) to grip a tube of diameter tube_d."""
    return (BORE_D - tube_d) / K_BORE + SQUEEZE


assert BRIDGE_X[1] < STOP_T < HANDLE_L - HANDLE_T / 2, "stop must land on the flat handle"

STATES = ("closed", "open")
PART_NAMES = ("half_a", "half_b", "hinge_pin", "tie_rod", "nut", "lever", "pivot_pin")


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def box(x0, x1, y0, y1, z0, z1) -> Part:
    """Axis-aligned box from min/max corners."""
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def zcyl(x, y, d, z0, z1) -> Part:
    """Cylinder parallel to Z at (x, y) spanning z0..z1."""
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


def ycyl(x, z, d, y0, y1) -> Part:
    """Cylinder parallel to Y at (x, z) spanning y0..y1."""
    return Pos(x, (y0 + y1) / 2, z) * (Rot(X=90) * Cylinder(d / 2, y1 - y0))


def single(shape) -> Part:
    """Return the shape as a Part holding exactly one solid."""
    solids = shape.solids()
    if len(solids) != 1:
        raise ValueError(f"expected 1 solid, got {len(solids)}")
    return Part(Compound([solids[0]]).wrapped)


BIG = 100.0


def bore_cyl() -> Part:
    return zcyl(0, 0, BORE_D, Z0 - 1, Z1 + 1)


def fillet_outer_ear(part: Part) -> Part:
    """R1 fillet on the four edges of the outer ear end face (x = EAR_X[1])."""
    face = part.faces().filter_by(Axis.X).sort_by(Axis.X)[-1]
    try:
        out = part.fillet(EAR_FILLET, face.edges())
        if out.is_valid:
            return out
    except Exception:  # fillet is optional
        pass
    return part


def rotate_about_hinge(part: Part, angle: float) -> Part:
    """Rotate a part about the hinge axis; + is CCW (closes the ear gap for B)."""
    return Pos(HINGE_X, 0, 0) * (Rot(Z=angle) * (Pos(-HINGE_X, 0, 0) * part))


# --------------------------------------------------------------------------
# Parts
# --------------------------------------------------------------------------
def make_half_a() -> Part:
    ring = zcyl(0, 0, RING_OD, Z0, Z1)
    ring = ring & box(-BIG, BIG, HALF_SPLIT, BIG, Z0, Z1)  # keep y >= 0.2
    ring = ring - box(0, BIG, -BIG, HALF_EAR_GAP, Z0 - 1, Z1 + 1)  # ear gap

    ear = box(EAR_X[0], EAR_X[1], HALF_EAR_GAP, EAR_TOP, Z0, Z1)
    body = ring + ear

    for z0, z1 in ((Z0, -B_KNUCKLE_HALF - KNUCKLE_GAP), (B_KNUCKLE_HALF + KNUCKLE_GAP, Z1)):
        body = body + zcyl(HINGE_X, 0, KNUCKLE_OD, z0, z1)
        body = body + box(WEB_X[0], WEB_X[1], HALF_SPLIT, WEB_Y, z0, z1)

    body = body - bore_cyl()
    body = body - ycyl(ROD_X, 0, EAR_HOLE_D, -BIG, BIG)
    body = body - zcyl(HINGE_X, 0, PRESS_HOLE_D, Z0 - 1, Z1 + 1)  # pin pressed in A
    return fillet_outer_ear(single(body))


def make_half_b() -> Part:
    ring = zcyl(0, 0, RING_OD, Z0, Z1)
    ring = ring & box(-BIG, BIG, -BIG, -HALF_SPLIT, Z0, Z1)  # keep y <= -0.2
    ring = ring - box(0, BIG, -HALF_EAR_GAP, BIG, Z0 - 1, Z1 + 1)  # ear gap

    ear = box(EAR_X[0], EAR_X[1], -EAR_TOP, -HALF_EAR_GAP, Z0, Z1)
    body = ring + ear

    z0, z1 = -B_KNUCKLE_HALF, B_KNUCKLE_HALF
    body = body + zcyl(HINGE_X, 0, KNUCKLE_OD, z0, z1)
    body = body + box(WEB_X[0], WEB_X[1], -WEB_Y, -HALF_SPLIT, z0, z1)

    body = body - bore_cyl()
    body = body - ycyl(ROD_X, 0, EAR_HOLE_D, -BIG, BIG)
    body = body - zcyl(HINGE_X, 0, PIN_HOLE_D, Z0 - 1, Z1 + 1)  # B turns on the pin
    return fillet_outer_ear(single(body))


def make_hinge_pin() -> Part:
    return single(zcyl(HINGE_X, 0, PIN_D, Z0, Z1))


def make_tie_rod() -> Part:
    shank = ycyl(ROD_X, 0, ROD_D, ROD_END_Y, PIVOT[1])
    eye = zcyl(PIVOT[0], PIVOT[1], EYE_OD, -EYE_T / 2, EYE_T / 2)
    rod = shank + eye
    rod = rod - zcyl(PIVOT[0], PIVOT[1], PIN_HOLE_D, -EYE_T, EYE_T)
    return single(rod)


def make_nut() -> Part:
    """Thumb nut, shown at the snug (zero-preload) setting. Bore = rod OD."""
    nut = ycyl(ROD_X, 0, NUT_D, *NUT_Y) - ycyl(ROD_X, 0, ROD_D, NUT_Y[0] - 1, NUT_Y[1] + 1)
    return single(nut)


def make_lever_local() -> Part:
    """Lever in its local frame: pivot at origin, handle along +x'."""
    a = math.radians(CAM_LOCAL_ANGLE)
    cx, cy = CAM_E * math.cos(a), CAM_E * math.sin(a)
    zin, zout = CHEEK_GAP, CHEEK_OUT

    cheeks = zcyl(cx, cy, 2 * CAM_R, -zout, -zin) + zcyl(cx, cy, 2 * CAM_R, zin, zout)

    tip_r = HANDLE_T / 2
    handle = box(BRIDGE_X[1], HANDLE_L - tip_r, -HANDLE_T / 2, HANDLE_T / 2, -zout, zout)
    handle = handle + zcyl(HANDLE_L - tip_r, 0, HANDLE_T, -zout, zout)  # R2.5 tip
    bridge = box(BRIDGE_X[0], BRIDGE_X[1], -HANDLE_T / 2, HANDLE_T / 2, -zout, zout)

    lever = cheeks + bridge + handle
    lever = lever - zcyl(0, 0, 2 * SLOT_R, -zin, zin)  # slot
    lever = lever - zcyl(0, 0, PRESS_HOLE_D, -zout - 1, zout + 1)  # pin pressed in cheeks
    return single(lever)


def place_lever(theta: float, local: Part | None = None) -> Part:
    local = local if local is not None else make_lever_local()
    return Pos(PIVOT[0], PIVOT[1], 0) * (Rot(Z=theta) * local)


def make_pivot_pin() -> Part:
    return single(zcyl(PIVOT[0], PIVOT[1], PIN_D, -CHEEK_OUT, CHEEK_OUT))


def cam_distance(theta: float) -> float:
    """Pivot to lowest cam point, straight down."""
    return CAM_R + CAM_E * math.cos(math.radians(theta + CAM_LOCAL_ANGLE + 90.0))


# --------------------------------------------------------------------------
# Assembly
# --------------------------------------------------------------------------
def build_parts(state: str = "closed") -> dict[str, Part]:
    """Return name -> Part for the given assembly state (snug nut setting)."""
    if state not in STATES:
        raise ValueError(f"state must be one of {STATES}")
    theta = LEVER_CLOSED if state == "closed" else LEVER_OPEN
    parts = {
        "half_a": make_half_a(),
        "half_b": make_half_b(),
        "hinge_pin": make_hinge_pin(),
        "tie_rod": make_tie_rod(),
        "nut": make_nut(),
        "lever": place_lever(theta),
        "pivot_pin": make_pivot_pin(),
    }
    for name, p in parts.items():
        p.label = name
    return parts


def assembly(state: str = "closed") -> Compound:
    parts = build_parts(state)
    return Compound(children=list(parts.values()), label=f"clamp_{state}")


def export_all() -> None:
    export_step(assembly("closed"), "quick_clamp.step")
    export_step(assembly("open"), "quick_clamp_open.step")


def report() -> None:
    print(f"PIVOT = ({PIVOT[0]:.3f}, {PIVOT[1]:.3f})")
    print(f"LEVER_CLOSED = {LEVER_CLOSED:.3f}  peak = {CAM_PEAK:.3f}  open = {LEVER_OPEN:.3f}"
          f"  stop at {STOP_T:.2f} from pivot")
    dc, dp, do = cam_distance(LEVER_CLOSED), cam_distance(CAM_PEAK), cam_distance(LEVER_OPEN)
    print(f"d closed={dc:.4f} peak={dp:.4f} open={do:.4f}  stroke={dc - do:.3f}  rise={dp - dc:.4f}")
    for d in (TUBE_D - TUBE_TOL, TUBE_D, TUBE_D + TUBE_TOL):
        c = closure_needed(d)
        print(f"tube {d:.1f}: nut advance {c:.3f}  ear gap left {EAR_GAP - c:.3f}"
              f"  release margin {dc - do - c:.3f}")


if __name__ == "__main__":
    report()
    parts = build_parts("closed")
    for name, p in parts.items():
        print(f"{name:10s} valid={p.is_valid} solids={len(p.solids())} vol={p.volume:9.2f}")
    export_all()
    print("wrote quick_clamp.step and quick_clamp_open.step")
