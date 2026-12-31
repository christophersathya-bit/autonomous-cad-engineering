"""Brief compliance + collision sweep for vise.py. Measures the built geometry.

Run: python check_vise.py   (exit code 1 if anything fails)
"""
import sys

from build123d import Align, Axis, Box, GeomType, Pos, Rot

import vise as v

TOL = 0.01          # mm, dimensional tolerance
VOL_TOL = 1e-3      # mm3, overlap below this counts as touching, not colliding
STEP = 5.0

results = []        # (brief line, check, measured, verdict)


def record(brief, check, measured, ok):
    results.append((brief, check, measured, "PASS" if ok else "FAIL"))


def region(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=Align.MIN)


def overlap(a, b):
    inter = a & b
    return inter.volume if inter is not None else 0.0


def near(a, b, tol=TOL):
    return abs(a - b) <= tol


fixed = v.make_fixed_body()
nut = v.make_nut()
BIG = 1000

# base top measured on plain base, away from channel, jaws and ears
base_probe = fixed & region(v.FIXED_FACE_X + 2, v.MOUNT_X - v.EAR_L / 2 - 2,
                            v.GUIDE_W / 2 + 1, v.JAW_W / 2 - 1, -1, 100)
base_top = base_probe.bounding_box().max.Z
# fixed jaw = the part of the body above the base top, in front of the guide
fixed_jaw = fixed & region(-1, v.FIXED_FACE_X + 0.5, -BIG, BIG, base_top + 1e-3, BIG)
fj = fixed_jaw.bounding_box()

# ------------------------------------------------------------ 1-2 jaw size
sj = (v.make_sliding_jaw(0) & region(-BIG, BIG, -BIG, BIG, base_top, BIG)).bounding_box()
record("Jaws 60 wide", "fixed jaw width (Y)", f"{fj.size.Y:.2f}", near(fj.size.Y, 60))
record("Jaws 60 wide", "sliding jaw width (Y)", f"{sj.size.Y:.2f}", near(sj.size.Y, 60))
record("Jaws 25 high", "fixed jaw height above base", f"{fj.max.Z - base_top:.2f}",
       near(fj.max.Z - base_top, 25))
record("Jaws 25 high", "sliding jaw height above base", f"{sj.max.Z - base_top:.2f}",
       near(sj.max.Z - base_top, 25))


# ------------------------------------------------------------ 3 opening range
def gap(opening=None):
    return v.make_sliding_jaw(opening).bounding_box().min.X - fj.max.X


record("Opening 0 to 50", "measured gap when closed", f"{gap(0):.2f}", near(gap(0), 0))
record("Opening 0 to 50", "measured gap when open", f"{gap(50):.2f}", near(gap(50), 50))
rejected = []
for bad in (-0.1, 50.1):
    try:
        v.make_sliding_jaw(bad)
    except ValueError:
        rejected.append(bad)
record("Opening 0 to 50", "positions outside 0..50 rejected", f"{rejected}", len(rejected) == 2)
travel_end = (fixed & region(v.FIXED_FACE_X + 1, BIG, -BIG, BIG, base_top + 0.1, BIG))
rear_front = travel_end.bounding_box().min.X
open_back = v.make_sliding_jaw(50).bounding_box().max.X
record("Opening 0 to 50", "room behind jaw at 50 (to rear block)",
       f"{rear_front - open_back:.2f}", rear_front - open_back > 0)

# ------------------------------------------------------------ 4 one M8 rod
asm = v.make_assembly(0)
labels = [c.label for c in asm.children]
rod = v.make_rod(0)
rod_cyl = [f for f in rod.faces() if f.geom_type == GeomType.CYLINDER]
rod_d = 2 * rod_cyl[0].radius
record("One M8 threaded rod", "rod count in assembly", f"{labels.count('m8_rod')}",
       labels.count("m8_rod") == 1)
record("One M8 threaded rod", "rod diameter", f"{rod_d:.2f}", near(rod_d, 8))
hole_ok = all(overlap(fixed, v.make_rod(o)) < VOL_TOL and overlap(v.make_sliding_jaw(o), v.make_rod(o)) < VOL_TOL
              for o in (0, 50))
record("One M8 threaded rod", "rod passes rear block and seats in jaw w/o interference",
       "0 overlap" if hole_ok else "overlap", hole_ok)
nb = nut.bounding_box()
engaged = all(v.make_rod(o).bounding_box().min.X < nb.min.X and
              v.make_rod(o).bounding_box().max.X > nb.max.X + 20
              for o in (0, 50))
record("One M8 threaded rod", "rod fully through nut + >=20 to turn, at 0 and 50",
       f"stick-out {v.make_rod(0).bounding_box().max.X - v.BASE_L:.0f}..."
       f"{v.make_rod(50).bounding_box().max.X - v.BASE_L:.0f}", engaged)

# ------------------------------------------------------------ 5 bought nut
record("Nut that you buy", "nut count in assembly", f"{labels.count('m8_nut')}",
       labels.count("m8_nut") == 1)
record("Nut that you buy", "M8 nut (AF13 x 6.5) fits pocket", f"overlap {overlap(fixed, nut):.4f}",
       overlap(fixed, nut) < VOL_TOL)
turned = Pos(0, 0, v.SCREW_Z) * Rot(30, 0, 0) * Pos(0, 0, -v.SCREW_Z) * nut
record("Nut that you buy", "nut cannot turn (30 deg turned nut collides)",
       f"overlap {overlap(fixed, turned):.1f}", overlap(fixed, turned) > 1)
lifted = fixed & region(nb.min.X, nb.max.X, nb.min.Y, nb.max.Y, nb.max.Z, BIG)
record("Nut that you buy", "pocket open to top (nut drops in)",
       f"material above nut {0 if lifted is None else lifted.volume:.1f}",
       lifted is None or lifted.volume < VOL_TOL)

# ------------------------------------------------------------ 6 fixed body + 2 holes
centres = set()
for f in fixed.faces():
    if f.geom_type == GeomType.CYLINDER and near(2 * f.radius, v.MOUNT_HOLE_D) \
            and abs(f.axis_of_rotation.direction.Z) > 0.99:
        c = f.axis_of_rotation.position
        centres.add((round(c.X, 2), round(c.Y, 2)))
through = all(overlap(fixed, Pos(x, y, -1) * v.Cylinder(v.MOUNT_HOLE_D / 2 - 0.05, 50,
                                                         align=(Align.CENTER, Align.CENTER, Align.MIN))) < VOL_TOL
              for x, y in centres)
record("Fixed body", "fixed body is one solid", f"{len(fixed.solids())}", len(fixed.solids()) == 1)
record("Two screw holes for the table", "vertical D5.5 holes found", f"{len(centres)}", len(centres) == 2)
record("Two screw holes for the table", "holes go through, clear of sliding jaw path",
       f"|y|={sorted(abs(c[1]) for c in centres)}",
       through and all(abs(c[1]) > v.JAW_W / 2 + v.MOUNT_CB_D / 2 for c in centres))

# ------------------------------------------------------------ 7 one sliding jaw
jaw = v.make_sliding_jaw(25)
record("One sliding jaw", "sliding jaw count / solids",
       f"{labels.count('sliding_jaw')} / {len(jaw.solids())}",
       labels.count("sliding_jaw") == 1 and len(jaw.solids()) == 1)

# ------------------------------------------------------------ 8 guide clearance
jb = jaw.bounding_box()
key = jaw & region(-BIG, BIG, -BIG, BIG, -BIG, base_top - 1e-3)
kb = key.bounding_box()
void = region(jb.min.X, jb.max.X, -v.JAW_W / 2 + 1, v.JAW_W / 2 - 1,
              fixed.bounding_box().min.Z + 1e-3, base_top - 1e-3) - fixed
vb = void.bounding_box()
side_l, side_r, bottom = kb.min.Y - vb.min.Y, vb.max.Y - kb.max.Y, kb.min.Z - vb.min.Z
min_dist = key.distance_to(fixed)
record("0.3 free space in guide", "key side gaps (left / right)", f"{side_l:.2f} / {side_r:.2f}",
       near(side_l, 0.3) and near(side_r, 0.3))
record("0.3 free space in guide", "key bottom gap", f"{bottom:.2f}", near(bottom, 0.3))
record("0.3 free space in guide", "min key-to-body distance", f"{min_dist:.2f}", near(min_dist, 0.3))

# ------------------------------------------------------------ 9 named jaw variable
saved = v.JAW_OPENING
v.JAW_OPENING = 40.0
g40 = gap()
v.JAW_OPENING = saved
record("Jaw position is a named variable", "JAW_OPENING=40 moves jaw to gap 40",
       f"{g40:.2f}", near(g40, 40))

# ------------------------------------------------------------ 10 no thread
types = sorted({f.geom_type.name for f in rod.faces()})
record("Do not model the thread", "rod faces are plain (no helix)",
       f"{len(rod.faces())} faces: {'/'.join(types)}",
       set(types) <= {"PLANE", "CYLINDER"} and len(rod.faces()) <= 3)

# ------------------------------------------------------------ collision sweep
sweep = []
opening = v.OPENING_MIN
while opening <= v.OPENING_MAX + 1e-9:
    j, r = v.make_sliding_jaw(opening), v.make_rod(opening)
    pairs = {"body/jaw": overlap(fixed, j), "body/rod": overlap(fixed, r),
             "jaw/rod": overlap(j, r), "nut/rod": overlap(nut, r), "body/nut": overlap(fixed, nut)}
    worst = max(pairs, key=pairs.get)
    sweep.append((opening, gap(opening), pairs[worst], worst, pairs[worst] < VOL_TOL))
    opening += STEP
all_clear = all(s[4] for s in sweep)
record("Opening 0 to 50", f"no collisions, 0..50 in steps of {STEP:g} ({len(sweep)} positions)",
       f"max overlap {max(s[2] for s in sweep):.4f} mm3", all_clear)

# ------------------------------------------------------------ report
print(f"\nCollision sweep (overlap < {VOL_TOL} mm3 = touching only)\n")
print("| opening | measured gap | worst pair | overlap mm3 | result |")
print("|---|---|---|---|---|")
for o, g, ov, pair, ok in sweep:
    print(f"| {o:g} | {g:.2f} | {pair} | {ov:.4f} | {'PASS' if ok else 'FAIL'} |")

print("\nBrief compliance\n")
print("| # | brief line | check | measured | result |")
print("|---|---|---|---|---|")
for i, (b, c, m, r) in enumerate(results, 1):
    print(f"| {i} | {b} | {c} | {m} | {r} |")
fails = sum(r[3] == "FAIL" for r in results)
print(f"\n{len(results) - fails}/{len(results)} passed")
sys.exit(1 if fails else 0)
