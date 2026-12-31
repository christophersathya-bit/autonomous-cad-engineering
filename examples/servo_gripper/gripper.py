"""Two-finger servo gripper (build123d). All dimensions in mm.

Mechanism: two equal spur gears (m=1.5, z=16). The driver gear presses on the servo
spline (plus the servo horn screw); the idler turns on an M3 screw threaded into
the frame. Each gear is one printed part with its finger, so the fingers move
equally and in opposite directions. The jaw gap runs from 0 (closed) to 40 (open).

Printed parts: frame (print upside down, plate on the bed), bottom_bar, finger_driver,
finger_idler (fingers print flat on their bottom face).
Hardware: 2x M3x8 (bottom bar -> frame), 1x M3x16 + one M3 washer (0.5 thick) for the
idler axle, and the servo horn screw (driver gear -> servo shaft).
"""
from pathlib import Path
from math import cos, sin, tan, atan, radians, degrees, pi, sqrt
from build123d import *

# ---------------- servo reference (measured from servo.step) ----------------
SERVO = import_step(Path(__file__).parent / "servo.step")
SHAFT = Vector(5.3, 0)          # output axis (x, y)
SHAFT_R, SHAFT_TOP = 2.4, 29.9
BOSS_R, BOSS_TOP = 5.9, 26.7
BODY_X, BODY_Y, BODY_TOP = 11.4, 6.1, 22.7
TAB_X, TAB_TOP, TAB_HOLE_X = 16.15, 18.4, 13.9

# ---------------- parameters ----------------
MOD, Z_TEETH, PA = 1.5, 16, 20.0   # m1.5 -> ~2.4 thick teeth at the pitch circle
BACKLASH = 0.15                 # total circular backlash
CD = MOD * Z_TEETH              # center distance = 24
IDLER = Vector(SHAFT.X - CD, 0)
XC = (SHAFT.X + IDLER.X) / 2    # gripper centerline
HALF = CD / 2

GEAR_Z0, GEAR_T = 27.0, 6.0     # gear/finger plane (0.3 above servo boss)
ARM_W, ARM_L = 6.0, 55.0
PAD_L, PAD_H = 15.0, 12.0
PLATE_Z0 = BODY_TOP
PLATE_TOP = 26.5                # 0.5 under the gears; idler rides on an M3 washer (0.5)
PLATE_Y = 9.0
CLR = 0.2
GAP_MIN, GAP_MAX = 0.0, 40.0


# ---------------- involute spur gear ----------------
def gear_profile(z, m, pa_deg, backlash, phase_deg=0.0, n_inv=12):
    rp = m * z / 2
    rb = rp * cos(radians(pa_deg))
    ra = rp + m
    rf = rp - 1.25 * m
    inv = lambda a: tan(a) - a
    # half tooth angle at the pitch circle (with backlash removed)
    half_pitch = (pi * m / 2 - backlash / 2) / (2 * rp)
    half_base = half_pitch + inv(radians(pa_deg))
    pts = []
    for k in range(z):
        c = radians(phase_deg) + 2 * pi * k / z
        flank = []
        for i in range(n_inv + 1):
            r = rb + (ra - rb) * i / n_inv
            a = half_base - inv(atan(sqrt(max(r * r - rb * rb, 0)) / rb))
            flank.append((r, a))
        # root -> involute up -> tip -> involute down -> root
        tooth = [(rf, c - half_base)] + [(r, c - a) for r, a in flank] + \
                [(r, c + a) for r, a in reversed(flank)] + [(rf, c + half_base)]
        pts += [(r * cos(t), r * sin(t)) for r, t in tooth]
    return Polyline(*pts, close=True)


def gear(phase_deg):
    face = make_face(gear_profile(Z_TEETH, MOD, PA, BACKLASH, phase_deg))
    return extrude(face, GEAR_T)


# ---------------- fingers ----------------
def finger(driver: bool):
    """Built in local coords with the pivot at the origin and Z=0 at the gear bottom.
    The inward direction (toward the centerline) is -X for the driver and +X for the idler."""
    s = -1 if driver else 1                        # inward sign
    # even tooth count: driver has a tooth at 180 deg (facing the idler); idler is offset half a pitch
    g = gear(0.0 if driver else 180.0 / Z_TEETH)
    arm = Pos(0, ARM_L / 2, GEAR_T / 2) * Box(ARM_W, ARM_L, GEAR_T)
    pad_w = HALF - ARM_W / 2                       # reaches the centerline -> gap 0 when closed
    pad = Pos(s * (ARM_W / 2 + pad_w / 2), ARM_L - PAD_L / 2, PAD_H / 2) * Box(pad_w, PAD_L, PAD_H)
    part = g + arm + pad
    if driver:
        # spline bore (press fit on the shaft), horn-screw hole and counterbore
        bore_d = SHAFT_TOP - GEAR_Z0
        part -= Pos(0, 0, bore_d / 2) * Cylinder(SHAFT_R, bore_d)
        part -= Pos(0, 0, GEAR_T / 2) * Cylinder(1.1, GEAR_T)
        part -= Pos(0, 0, GEAR_T - 0.5) * Cylinder(2.3, 1.0)
    else:
        part -= Pos(0, 0, GEAR_T / 2) * Cylinder(1.65, GEAR_T)   # M3 clearance
    return part


# ---------------- frame + bottom clamp ----------------
# The servo tab holes sit only 2.5 from the body, so no >=2 wall can surround a screw
# there. The servo is instead clamped between the frame plate (on the body top,
# located by the boss hole) and a bottom bar fastened with 2x M3 into the end walls,
# which stand outside the tabs.
WALL_X0 = TAB_X + CLR            # 16.35, inner face of end walls
WALL_W = 7.5
WALL_X1 = WALL_X0 + WALL_W       # 23.35
WALL_Y = 5.0
CLAMP_HOLE_X = (WALL_X0 + WALL_X1) / 2
BAR_T, LIP_H, LIP_T = 3.0, 4.0, 2.5


def frame():
    pz0, pz1 = PLATE_Z0, PLATE_TOP
    plate = Pos(0, 0, (pz0 + pz1) / 2) * Box(2 * WALL_X1, 2 * PLATE_Y, pz1 - pz0)
    walls = [Pos(sx * (WALL_X0 + WALL_W / 2), 0, pz0 / 2) * Box(WALL_W, 2 * WALL_Y, pz0)
             for sx in (-1, 1)]
    col_z0 = TAB_TOP + CLR                          # idler column, above the left tab
    col = Pos(IDLER.X, 0, (col_z0 + pz0) / 2) * Cylinder(4.0, pz0 - col_z0)
    f = plate + walls[0] + walls[1] + col
    f -= Pos(SHAFT.X, SHAFT.Y, (pz0 + pz1) / 2) * Cylinder(BOSS_R + 0.1, pz1 - pz0 + 1)
    # M3 tapping hole for the idler axle
    f -= Pos(IDLER.X, 0, (col_z0 + pz1) / 2) * Cylinder(1.25, pz1 - col_z0 + 0.01)
    # M3 tapping holes for the bottom bar screws (10 deep)
    for sx in (-1, 1):
        f -= Pos(sx * CLAMP_HOLE_X, 0, 5) * Cylinder(1.25, 10.01)
    return f


def bottom_bar():
    bar = Pos(0, 0, -BAR_T / 2) * Box(2 * WALL_X1, 2 * (BODY_Y + CLR + LIP_T), BAR_T)
    bar += Pos(0, 0, -BAR_T / 2) * Box(2 * WALL_X1, 2 * WALL_Y, BAR_T)
    for sy in (-1, 1):   # side lips locate the servo body in Y
        bar += Pos(0, sy * (BODY_Y + CLR + LIP_T / 2), LIP_H / 2) * Box(2 * BODY_X, LIP_T, LIP_H)
    for sx in (-1, 1):
        bar -= Pos(sx * CLAMP_HOLE_X, 0, -BAR_T / 2) * Cylinder(1.7, BAR_T + 0.01)
    return bar


# ---------------- kinematics ----------------
def gap(theta_deg):
    """Narrowest jaw gap for a rotation of theta (each finger outward)."""
    t = radians(theta_deg)
    y_in = ARM_L - PAD_L                          # inner end of the pad face governs
    return 2 * (y_in * sin(t) + HALF * (1 - cos(t)))


def angle_for_gap(g):
    lo, hi = 0.0, 90.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if gap(mid) < g else (lo, mid)
    return (lo + hi) / 2


def assembly(theta_deg):
    fd = Pos(SHAFT.X, SHAFT.Y, GEAR_Z0) * Rot(0, 0, -theta_deg) * FINGER_D
    fi = Pos(IDLER.X, IDLER.Y, GEAR_Z0) * Rot(0, 0, theta_deg) * FINGER_I
    return fd, fi


def pad_solid(driver: bool, theta_deg: float):
    s = -1 if driver else 1
    pad_w = HALF - ARM_W / 2
    pad = Pos(s * (ARM_W / 2 + pad_w / 2), ARM_L - PAD_L / 2, PAD_H / 2) * Box(pad_w, PAD_L, PAD_H)
    piv = SHAFT if driver else IDLER
    return Pos(piv.X, piv.Y, GEAR_Z0) * Rot(0, 0, -theta_deg if driver else theta_deg) * pad


FINGER_D = finger(True)
FINGER_I = finger(False)
FRAME = frame()
BAR = bottom_bar()


# ---------------- purchased hardware (simplified, for collision checks) ----------------
# Threaded shanks are modelled at the tapping-hole diameter so that the threads
# cutting into plastic do not show up as interference.
def screw(head_d, head_h, shank_d, length):
    """Head on top of z=0, shank pointing down to z=-length."""
    return (Pos(0, 0, head_h / 2) * Cylinder(head_d / 2, head_h) +
            Pos(0, 0, -length / 2) * Cylinder(shank_d / 2, length))


IDLER_SCREW_L = 12.0
TOP = GEAR_Z0 + GEAR_T                                          # 33.0
HW_IDLER_SCREW = Pos(IDLER.X, 0, TOP) * screw(5.5, 3.0, 2.5, IDLER_SCREW_L)
HW_WASHER = Pos(IDLER.X, 0, (PLATE_TOP + GEAR_Z0) / 2) * (
    Cylinder(3.5, GEAR_Z0 - PLATE_TOP) - Cylinder(1.6, GEAR_Z0 - PLATE_TOP))
HW_BAR_SCREWS = [Pos(sx * CLAMP_HOLE_X, 0, -BAR_T) * Rot(180, 0, 0) * screw(5.5, 3.0, 2.5, 8.0)
                 for sx in (-1, 1)]
# servo horn screw (about M2x5): head in the counterbore, shank modelled down to the shaft top
HW_HORN_SCREW_LOCAL = Pos(0, 0, GEAR_T - 1.0) * screw(4.0, 1.5, 2.0, GEAR_T - 1.0 - (SHAFT_TOP - GEAR_Z0))


# ---------------- grip force ----------------
SERVO_TORQUE = 0.18      # N*m (servo stall rating)
MESH_EFF = 0.95          # typical spur gear mesh efficiency (0.95 assumed)


def grip_force(contact_y_mm, eff=1.0):
    """Normal force from each pad for a pad contact at distance contact_y along the arm.
    The pad normal is perpendicular to the arm, so its lever arm about the pivot is
    contact_y. Driver: N*L = T - Ft*r. Idler: N*L = eff*Ft*r. Together N = T / (L*(1 + 1/eff))."""
    L = contact_y_mm / 1000
    return SERVO_TORQUE / (L * (1 + 1 / eff))


def mesh_force(contact_y_mm, eff=1.0):
    return grip_force(contact_y_mm, eff) * contact_y_mm / (eff * MOD * Z_TEETH / 2)


if __name__ == "__main__":
    th_open = angle_for_gap(GAP_MAX)
    lines = ["# Gripper check report", "",
             f"Servo rotation for jaw gap {GAP_MIN:.0f} -> {GAP_MAX:.0f}: 0 -> {th_open:.2f} deg", ""]

    def vol(a, b):
        r = a & b
        return sum(s.volume for s in r.solids()) if r is not None else 0.0

    # contacts that are intended by the design (zero distance is expected)
    INTENDED = {("servo", "frame"): "plate sits on servo top",
                ("servo", "bar"): "bar clamps servo bottom",
                ("frame", "bar"): "bar screwed to end walls",
                ("servo", "driver"): "gear bore on spline",
                ("driver", "idler"): "gear mesh (backlash 0.15)",
                ("frame", "washer"): "washer on plate",
                ("idler", "washer"): "idler gear rides on washer",
                ("idler", "idler_screw"): "screw head clamps / axle",
                ("frame", "idler_screw"): "threads in frame",
                ("washer", "idler_screw"): "washer on screw",
                ("bar", "bar_screws"): "screw heads on bar",
                ("frame", "bar_screws"): "threads in end walls",
                ("driver", "horn_screw"): "head in counterbore",
                ("servo", "horn_screw"): "screw threads into shaft"}

    print(lines[2])
    for name, th in (("closed", 0.0), ("half", th_open / 2), ("open", th_open)):
        fd, fi = assembly(th)
        horn = Pos(SHAFT.X, SHAFT.Y, GEAR_Z0) * Rot(0, 0, -th) * HW_HORN_SCREW_LOCAL
        parts = {"servo": SERVO, "frame": FRAME, "bar": BAR, "driver": fd, "idler": fi,
                 "idler_screw": HW_IDLER_SCREW, "washer": HW_WASHER,
                 "bar_screws": Compound(HW_BAR_SCREWS), "horn_screw": horn}
        jaw = pad_solid(True, th).distance_to(pad_solid(False, th))
        lines += [f"## {name}: servo {th:.2f} deg, jaw gap {jaw:.2f} mm", "",
                  "| pair | interference mm^3 | min distance mm | status |", "|---|---|---|---|"]
        keys = list(parts)
        n_bad = 0
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                v = vol(parts[a], parts[b])
                d = parts[a].distance_to(parts[b])
                why = INTENDED.get((a, b)) or INTENDED.get((b, a))
                if name == "closed" and (a, b) == ("driver", "idler"):
                    why = "gear mesh + pads touch (gap 0)"
                if v > 1e-3:
                    status, n_bad = "COLLISION", n_bad + 1
                elif d < 0.05:
                    status = f"contact, intended: {why}" if why else "UNEXPECTED CONTACT"
                    n_bad += 0 if why else 1
                else:
                    status = "clear"
                lines.append(f"| {a} / {b} | {v:.3f} | {d:.2f} | {status} |")
        lines.append("")
        print(f"[{name}] {th:5.2f} deg, jaw gap {jaw:.2f}, problems: {n_bad}")
        asm = Compound([SERVO, FRAME, BAR, fd, fi, HW_IDLER_SCREW, HW_WASHER, *HW_BAR_SCREWS, horn])
        export_step(asm, f"gripper_{name}.step")

    # grip force
    lines += ["## Grip force", "",
              f"Servo torque {SERVO_TORQUE} N*m. Equal gears (1:1), so each finger gives the same "
              "normal force N, and N*L_driver + N*L_idler = T (ideal), i.e. N = T/(2L).", "",
              "| contact point (along arm) | L mm | N per finger, ideal | N, mesh eff 0.95 | gear mesh force |",
              "|---|---|---|---|---|"]
    for label, y in (("finger tip (pad end)", ARM_L), ("pad middle", ARM_L - PAD_L / 2),
                     ("pad inner end (contact point when open)", ARM_L - PAD_L)):
        lines.append(f"| {label} | {y:.1f} | {grip_force(y):.2f} N | "
                     f"{grip_force(y, MESH_EFF):.2f} N | {mesh_force(y, MESH_EFF):.1f} N |")
    lines += ["", "With the fingers rotated by theta, the pad normal tilts by theta, so of N only "
              "N*cos(theta) squeezes and N*sin(theta) pushes the object out toward the tips:", "",
              "| object width mm | servo deg | N (contact at pad inner end) | squeeze N*cos | push-out N*sin |",
              "|---|---|---|---|---|"]
    for w in (10, 20, 30, 40):
        t = angle_for_gap(w)
        n = grip_force(ARM_L - PAD_L, MESH_EFF)
        lines.append(f"| {w} | {t:.1f} | {n:.2f} N | {n * cos(radians(t)):.2f} N | {n * sin(radians(t)):.2f} N |")
    open("gripper_report.md", "w").write("\n".join(lines) + "\n")

    # printed parts + parts list
    PLA = 1.24e-3   # g/mm^3
    printed = (("frame", FRAME, "print upside down (plate on bed)"),
               ("bottom_bar", BAR, "print flat, lips up"),
               ("finger_driver", FINGER_D, "print flat, gear face down"),
               ("finger_idler", FINGER_I, "print flat, gear face down"))
    pl = ["# Parts list", "", "## Printed (PLA/PETG, >= 2 mm walls)", "",
          "| # | part | file | qty | size mm (X x Y x Z) | volume cm^3 | mass PLA g | orientation |",
          "|---|---|---|---|---|---|---|---|"]
    for i, (n, p, ori) in enumerate(printed, 1):
        assert p.is_valid, n
        export_stl(p, f"{n}.stl")
        bb = p.bounding_box().size
        pl.append(f"| {i} | {n} | {n}.stl | 1 | {bb.X:.1f} x {bb.Y:.1f} x {bb.Z:.1f} | "
                  f"{p.volume / 1000:.2f} | {p.volume * PLA:.1f} | {ori} |")
    pl += ["", "## Purchased", "",
           "| # | part | qty | use |", "|---|---|---|---|",
           "| 5 | Micro servo (servo.step, SG90 class, 0.18 N*m) | 1 | drive |",
           f"| 6 | M3 x {IDLER_SCREW_L:.0f} socket head screw | 1 | idler axle, threads into frame |",
           "| 7 | M3 washer, 7 OD x 0.5 | 1 | spacer under idler gear |",
           "| 8 | M3 x 8 socket head screw | 2 | bottom bar to frame end walls |",
           "| 9 | Servo horn screw (M2 x ~5, comes with the servo) | 1 | driver gear to servo shaft |",
           "", "Optional: rubber or TPU pads glued to the jaw faces for more friction."]
    open("parts_list.md", "w").write("\n".join(pl) + "\n")
    print("wrote gripper_report.md, parts_list.md, gripper_{closed,half,open}.step, STLs")
