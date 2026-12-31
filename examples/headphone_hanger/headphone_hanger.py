"""Headphone wall hanger, modelled directly in PRINT orientation.

Print coordinates (mm):
  Z  = up on the printer  = distance out from the wall (wall face is Z = 0, on the bed)
  Y  = "up" when mounted on the wall
  X  = left/right when mounted

So the part prints with its back plate flat on the bed and the arm standing
straight up. Every side wall is vertical, the only down-facing slopes are 45 deg
ramps, and the screw holes are vertical with countersinks opening upward.
"""
import math
import numpy as np
from build123d import *

# ---------------- parameters ----------------
PLATE_W, PLATE_T = 50.0, 6.0          # plate width (X) and thickness (Z)
PLATE_Y0, PLATE_Y1 = -72.0, 34.0      # plate extent along wall-vertical
PLATE_R = 8.0                          # plate corner radius (2D, vertical edges)

REST_W = 40.0                          # rest width across the headband (X)
CROWN = 6.0                            # height of the curved crown over 40 mm
ARM_BOT = -22.0                        # underside of the arm (Y)
ARM_END = 114.0                        # tip of the arm (Z)

BUMP_PEAK_Z, BUMP_H = 56.0, 6.0        # stop ridge on the wall side of the rest
LIP_START_Z, LIP_H = 102.0, 12.0       # 45 deg lip at the outer end

SCREW_Y = (22.0, -60.0)                # two screw positions (Y), X = 0
HOLE_D, CSK_D = 4.5, 9.0               # 4 mm wood screw, 90 deg countersink

OVERHANG_LIMIT = 45.0                  # degrees from horizontal

# ---------------- geometry ----------------
# Back plate: on the bed, Z = 0 .. PLATE_T
plate_sk = RectangleRounded(PLATE_W, PLATE_Y1 - PLATE_Y0, PLATE_R)
plate = extrude(Pos(0, (PLATE_Y0 + PLATE_Y1) / 2) * plate_sk, PLATE_T)
plate = chamfer(plate.edges().group_by(Axis.Z)[-1], 1.0)   # top edges -> face up

# Arm cross-section (XY): 40 wide, convex arc top (the curved rest), rounded bottom
half = REST_W / 2
with BuildSketch() as arm_sk:
    with BuildLine():
        l1 = Line((-half, ARM_BOT), (-half, -CROWN))
        a = ThreePointArc((-half, -CROWN), (0, 0), (half, -CROWN))
        l2 = Line((half, -CROWN), (half, ARM_BOT))
        l3 = Line((half, ARM_BOT), (-half, ARM_BOT))
    make_face()
    fillet(arm_sk.vertices().group_by(Axis.Y)[0], 4)
arm = Pos(0, 0, PLATE_T - 0.5) * extrude(arm_sk.sketch, ARM_END - PLATE_T + 0.5)


def ridge(points_zy, width):
    """Prism from a (Z, Y) side-profile polygon, spanning X = +-width/2."""
    pts = [(-width / 2, y, z) for z, y in points_zy]
    face = Face(Wire.make_polygon([Vector(*p) for p in pts], close=True))
    return extrude(face, width, dir=(1, 0, 0))


# Stop ridge: 45 deg up toward the peak, 45 deg back down onto the rest
bump = ridge([(BUMP_PEAK_Z - BUMP_H - 16, -16), (BUMP_PEAK_Z, BUMP_H),
              (BUMP_PEAK_Z + BUMP_H + 16, -16)], REST_W)
# Outer lip: 45 deg inner face rising to LIP_H at the tip
assert LIP_START_Z + LIP_H == ARM_END
lip = ridge([(LIP_START_Z - 12, -12), (ARM_END, LIP_H), (ARM_END, -12)], REST_W)

# Gusset under the arm (wall-down side): hypotenuse faces up while printing
G = 26.0
gusset = ridge([(PLATE_T - 0.5, ARM_BOT + 2), (PLATE_T - 0.5, ARM_BOT - G),
                (PLATE_T + G, ARM_BOT + 2)], 10.0)

body = plate + arm + bump + lip + gusset

# Screw holes: vertical in print, countersink opens upward (toward the screw head)
csk_depth = (CSK_D - HOLE_D) / 2  # 90 deg
for y in SCREW_Y:
    body -= Pos(0, y, 0) * Cylinder(HOLE_D / 2, PLATE_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body -= Pos(0, y, PLATE_T - csk_depth) * Cone(HOLE_D / 2, CSK_D / 2 + 0.01, csk_depth + 0.01,
                                               align=(Align.CENTER, Align.CENTER, Align.MIN))

body = body.clean()
assert body.is_valid, "invalid solid"
assert len(body.solids()) == 1, "expected one solid"

# ---------------- exports ----------------
export_step(body, "headphone_hanger.step")
export_stl(body, "headphone_hanger.stl", tolerance=0.01, angular_tolerance=0.1)

# ---------------- checks ----------------
bb = body.bounding_box()
print(f"bounding box  X {bb.min.X:.1f}..{bb.max.X:.1f}  Y {bb.min.Y:.1f}..{bb.max.Y:.1f}"
      f"  Z {bb.min.Z:.1f}..{bb.max.Z:.1f}   volume {body.volume/1000:.1f} cm3")

# Rest location: top of the arm between the stop ridge and the lip, measured at X = 0
rest_from = BUMP_PEAK_Z + BUMP_H          # ridge back on the arm crown (Y = 0) at the centre
rest_to = LIP_START_Z
print(f"rest: {REST_W:.0f} wide (X), curved crown R = {(half**2 + CROWN**2)/(2*CROWN):.1f}, "
      f"spans {rest_from:.0f}..{rest_to:.0f} mm from the wall")
assert rest_from >= 60.0

cos_lim = math.cos(math.radians(OVERHANG_LIMIT))
TOL = 1e-6


def check_brep(shape):
    """Sample normals on every B-rep face; down-facing faces must be >= 45 deg."""
    bad = []
    for i, f in enumerate(shape.faces()):
        worst = 1.0
        for u in np.linspace(0.02, 0.98, 9):
            for v in np.linspace(0.02, 0.98, 9):
                try:
                    p = f.position_at(u, v)
                    n = f.normal_at(p)
                except Exception:
                    continue
                worst = min(worst, n.Z)
        fb = f.bounding_box()
        on_bed = fb.max.Z < 1e-6
        if worst < -cos_lim - TOL and not on_bed:
            bad.append((i, f.geom_type, worst, fb.min.Z))
    return bad


def check_mesh(path):
    """Read the written binary STL and test every triangle."""
    data = open(path, "rb").read()
    n = int.from_bytes(data[80:84], "little")
    rec = np.frombuffer(data[84:84 + n * 50], dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
    v = rec["v"].astype(float)
    nrm = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    area = np.linalg.norm(nrm, axis=1)
    keep = area > 1e-12
    nz = nrm[keep, 2] / area[keep]
    zmax = v[keep, :, 2].max(axis=1)
    down = nz < 0
    on_bed = zmax < 1e-4
    too_flat = down & ~on_bed & (nz < -cos_lim - 1e-4)
    # tilt of each down-facing surface from horizontal (90 = vertical wall)
    tilt = np.degrees(np.arccos(np.clip(-nz[down & ~on_bed], 0, 1)))
    return n, int(too_flat.sum()), (tilt.min() if tilt.size else 90.0), int((down & on_bed).sum())


bad = check_brep(body)
print(f"B-rep: {len(body.faces())} faces; down-facing faces flatter than 45 deg (off the bed): {len(bad)}")
for b in bad:
    print("   ", b)

ntri, nbad, min_tilt, nbed = check_mesh("headphone_hanger.stl")
print(f"STL:   {ntri} triangles; {nbed} on the bed (first layer); "
      f"flattest down-facing surface above the bed = {min_tilt:.2f} deg from horizontal; violations: {nbad}")
assert not bad and nbad == 0, "overhang check FAILED"
print("Overhang check PASSED")
