"""One stage of a scissor lift, built with build123d. All sizes in mm.

Layout (X = lift direction, Y = across the lift, Z = up):
  * base plate on the ground (z = 0 .. PLATE_T)
  * two scissor pairs, one at -Y and one at +Y
  * each pair = two crossed arms, side by side in Y with a small washer gap,
    joined by a centre pin; one arm end of each arm is on a fixed pin at
    x = X_FIXED, the other end slides as the lift opens
  * top plate resting on the upper arm pins

Run:  python scissor_lift.py   -> sweep 5..70 deg, collision + height table,
                             STEP files for 10, 40 and 70 deg.
"""
from itertools import combinations
from math import cos, sin, tan, radians, degrees, atan2, hypot

from build123d import Box, Cylinder, Compound, Pos, Rot, export_step

# ---------------------------------------------------------------- parameters
LIFT_ANGLE = 40.0          # deg, angle of the arms from horizontal (the pose)

ARM_L = 200.0              # overall arm length
ARM_W = 20.0               # arm width (in the plane of motion)
ARM_T = 5.0                # arm thickness (across the lift, Y)
PIN_D = 6.0                # pin hole diameter
PIN_SPAN = ARM_L - ARM_W   # 180: end pins sit ARM_W/2 from each rounded end

PLATE_L = 210.0
PLATE_W = 80.0
PLATE_T = 5.0
PIN_CLEAR = 2.0            # gap between rounded arm end and a plate face
PIN_H = ARM_W / 2 + PIN_CLEAR   # pin axis distance from the plate face

PAIR_Y = 30.0              # each pair is centred on y = +/-PAIR_Y
WASHER = 1.0               # Y gap between the two arms of a pair
X_FIXED = -PIN_SPAN / 2    # x of the fixed (non-sliding) pins


# ---------------------------------------------------------------- parts
def make_arm(p1, p2, y0):
    """Rounded-end arm from pin p1=(x,z) to pin p2=(x,z), occupying y0..y0+ARM_T."""
    span = hypot(p2[0] - p1[0], p2[1] - p1[1])
    ang = degrees(atan2(p2[1] - p1[1], p2[0] - p1[0]))
    yc = y0 + ARM_T / 2
    # built horizontal along +X from the origin, then rotated/moved
    arm = Pos(span / 2, yc, 0) * Box(span, ARM_T, ARM_W)
    for x in (0, span):
        arm += Pos(x, yc, 0) * Rot(90, 0, 0) * Cylinder(ARM_W / 2, ARM_T)
    for x in (0, span / 2, span):
        arm -= Pos(x, yc, 0) * Rot(90, 0, 0) * Cylinder(PIN_D / 2, ARM_T)
    # Rot about Y by -ang lifts +X toward +Z
    return Pos(p1[0], 0, p1[1]) * Rot(0, -ang, 0) * arm


def build_stage(angle_deg=LIFT_ANGLE):
    """Return {name: solid} for the stage at the given lift angle."""
    a = radians(angle_deg)
    z_lo = PLATE_T + PIN_H                       # lower pin axis height
    z_hi = z_lo + PIN_SPAN * sin(a)              # upper pin axis height
    x_slide = X_FIXED + PIN_SPAN * cos(a)        # sliding pin x

    parts = {
        "base_plate": Pos(0, 0, PLATE_T / 2) * Box(PLATE_L, PLATE_W, PLATE_T),
        "top_plate": Pos(0, 0, z_hi + PIN_H + PLATE_T / 2)
        * Box(PLATE_L, PLATE_W, PLATE_T),
    }
    for side, s in (("L", -1), ("R", 1)):
        # outer arm: fixed at the bottom, slides at the top
        y_out = s * (PAIR_Y + WASHER / 2) - (ARM_T if s < 0 else 0)
        # inner arm: slides at the bottom, fixed at the top
        y_in = s * (PAIR_Y - WASHER / 2) - (0 if s < 0 else ARM_T)
        parts[f"arm_{side}_outer"] = make_arm((X_FIXED, z_lo), (x_slide, z_hi), y_out)
        parts[f"arm_{side}_inner"] = make_arm((x_slide, z_lo), (X_FIXED, z_hi), y_in)
    return parts


# ---------------------------------------------------------------- checks
def check_pose(angle_deg):
    parts = build_stage(angle_deg)
    hits, min_gap = [], float("inf")
    for (na, sa), (nb, sb) in combinations(parts.items(), 2):
        vol = (sa & sb).volume
        if vol > 1e-6:
            hits.append(f"{na}x{nb} ({vol:.1f} mm3)")
        else:
            min_gap = min(min_gap, sa.distance_to(sb))
    bb = Compound(list(parts.values())).bounding_box()
    return parts, hits, min_gap, bb


def save_pose(angle_deg, parts=None):
    parts = parts or build_stage(angle_deg)
    for name, solid in parts.items():
        solid.label = name
    fname = f"scissor_{int(angle_deg):02d}deg.step"
    export_step(Compound(children=list(parts.values()), label=f"scissor_{angle_deg}deg"), fname)
    return fname


def push_needed(angle_deg, load=1.0):
    """force from the side that lifts the load, without friction; at 0 degrees no force is enough"""
    return load / tan(radians(angle_deg)) if angle_deg else float("inf")


if __name__ == "__main__":
    save_at = {10, 40, 70}
    print(f"{'angle':>5} | {'top [mm]':>8} | {'expected':>8} | {'length':>6} | "
          f"{'min gap':>7} | collisions")
    print("-" * 70)
    for ang in range(5, 71, 5):
        parts, hits, gap, bb = check_pose(ang)
        expected = 2 * PLATE_T + 2 * PIN_H + PIN_SPAN * sin(radians(ang))
        print(f"{ang:>5} | {bb.max.Z:8.2f} | {expected:8.2f} | {bb.size.X:6.1f} | "
              f"{gap:7.2f} | {', '.join(hits) if hits else 'none'}")
        if ang in save_at:
            save_at.discard(ang)
            print(f"        saved {save_pose(ang, parts)}")
