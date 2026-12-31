"""Build one pipe saddle per row of saddles.csv, test each part, write results.csv.

Geometry (mm). Pipe axis runs along Y. Base plane is z = 0.
  - Half ring: inner radius R = pipe_outside/2, outer radius Ro = R + wall, z >= 0.
  - Two flat ears, thickness = wall, lying on z = 0..wall, from x = +-Ro outwards
    by ear_len = 2.5 * screw.
  - One through hole (diameter = screw) in the middle of each ear, along Z.
  - Saddle width (along the pipe) = width.
"""
import csv
import math
from pathlib import Path

from build123d import Box, Cylinder, Pos, Rot, Align, GeomType, export_step

HERE = Path(__file__).parent
OUT = HERE / "parts"
EAR_FACTOR = 2.5       # ear length = 2.5 x screw diameter
MIN_WALL = 1.0         # thinner than this is not a usable part
MIN_EDGE = 1.0         # minimum material around a screw hole


def check_row(r):
    """Return a list of reasons the row makes no sense (empty list = OK)."""
    p, w, t, s = r["pipe_outside"], r["width"], r["wall"], r["screw"]
    why = []
    for k in ("pipe_outside", "width", "wall", "screw"):
        if not r[k] > 0:
            why.append(f"{k} must be > 0 (got {r[k]})")
    if why:
        return why
    if t < MIN_WALL:
        why.append(f"wall {t} mm is below {MIN_WALL} mm: far too thin for a saddle "
                   f"(the other rows of this size use 3.5 mm, so 0.3 looks like a typo)")
    if w - s < 2 * MIN_EDGE:
        why.append(f"screw hole {s} mm leaves < {MIN_EDGE} mm each side in width {w} mm")
    if t > p / 2:
        why.append(f"wall {t} mm is larger than the pipe radius {p/2} mm")
    return why


def build(p, w, t, s):
    R, Ro = p / 2, p / 2 + t
    ear = EAR_FACTOR * s
    # half ring: full tube along Y, keep z >= 0
    tube = Rot(90, 0, 0) * (Cylinder(Ro, w) - Cylinder(R, w))
    half = tube & Box(2 * Ro, w, Ro, align=(Align.CENTER, Align.CENTER, Align.MIN))
    part = half
    hx = Ro + ear / 2
    # ears start at R (overlapping the ring leg, which is already solid) so the
    # union fuses into one body instead of three bodies touching at a face
    ex = (R + Ro + ear) / 2
    for sign in (-1, 1):
        part += Pos(sign * ex, 0, 0) * Box(Ro + ear - R, w, t,
                                           align=(Align.CENTER, Align.CENTER, Align.MIN))
    for sign in (-1, 1):
        part -= Pos(sign * hx, 0, t / 2) * Cylinder(s / 2, 2 * t)
    return part, R, Ro, ear


def test(part, p, w, t, s, R, Ro, ear):
    """Return dict of measured values and a list of failures."""
    fails = []
    solids = part.solids()
    if len(solids) != 1:
        fails.append(f"{len(solids)} solids")
    if not part.is_valid:
        fails.append("invalid shape")
    vol = part.volume
    # corner the ear fills outside the ring: rect [R,Ro]x[0,t] minus its part
    # inside the circle of radius Ro.  F = antiderivative of sqrt(Ro^2 - x^2)
    F = lambda x: (x * math.sqrt(max(Ro**2 - x**2, 0)) + Ro**2 * math.asin(x / Ro)) / 2
    xc = max(math.sqrt(max(Ro**2 - t**2, 0)), R)
    inside = t * (xc - R) + F(Ro) - F(xc)
    corner = t * (Ro - R) - inside
    expect =(math.pi / 2 * (Ro**2 - R**2) + 2 * (ear * t + corner)) * w \
        - 2 * math.pi * (s / 2) ** 2 * t
    if abs(vol - expect) > 1e-6 * expect:
        fails.append(f"volume {vol:.3f} != {expect:.3f}")
    bb = part.bounding_box()
    want = (2 * (Ro + ear), w, Ro)
    got = (bb.size.X, bb.size.Y, bb.size.Z)
    for name, g, e in zip("XYZ", got, want):
        if abs(g - e) > 1e-3:
            fails.append(f"size {name} {g:.3f} != {e:.3f}")
    if abs(bb.min.Z) > 1e-6:
        fails.append("base not on z=0")
    # bore: cylindrical faces of radius R (pipe seat)
    cyl = [f for f in part.faces() if f.geom_type == GeomType.CYLINDER]
    radii = [round(f.radius, 4) for f in cyl]
    holes = sum(1 for r in radii if abs(r - s / 2) < 1e-4)
    seat = sum(1 for r in radii if abs(r - R) < 1e-4)
    if holes != 2:
        fails.append(f"{holes} screw holes")
    if seat < 1:
        fails.append("no pipe seat of radius R")
    # material around each hole: edge distance in X and Y
    edge = min(ear / 2 - s / 2, w / 2 - s / 2)
    if edge < MIN_EDGE - 1e-9:
        fails.append(f"hole edge margin {edge:.2f} mm")
    return dict(volume_mm3=round(vol, 3), expected_mm3=round(expect, 3),
                size_x=round(got[0], 3), size_y=round(got[1], 3), size_z=round(got[2], 3),
                holes=holes, hole_edge_mm=round(edge, 3)), fails


def main():
    OUT.mkdir(exist_ok=True)
    rows = list(csv.DictReader(open(HERE / "saddles.csv", newline="")))
    results = []
    for raw in rows:
        r = {k: (float(v) if k != "name" else v.strip()) for k, v in raw.items()}
        base = dict(name=r["name"], pipe_outside=r["pipe_outside"], width=r["width"],
                    wall=r["wall"], screw=r["screw"])
        why = check_row(r)
        if why:
            results.append({**base, "status": "SKIPPED", "file": "", "notes": "; ".join(why)})
            print(f"{r['name']}: SKIPPED - {'; '.join(why)}")
            continue
        part, R, Ro, ear = build(r["pipe_outside"], r["width"], r["wall"], r["screw"])
        meas, fails = test(part, r["pipe_outside"], r["width"], r["wall"], r["screw"], R, Ro, ear)
        fname = f"{r['name']}.step"
        if not fails:
            export_step(part, str(OUT / fname))
        status = "PASS" if not fails else "FAIL"
        results.append({**base, "status": status, "file": fname if not fails else "",
                        **meas, "notes": "; ".join(fails)})
        print(f"{r['name']}: {status} vol={meas['volume_mm3']} {'; '.join(fails)}")

    cols = ["name", "pipe_outside", "width", "wall", "screw", "status", "file",
            "volume_mm3", "expected_mm3", "size_x", "size_y", "size_z", "holes",
            "hole_edge_mm", "notes"]
    with open(HERE / "results.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=cols)
        wr.writeheader()
        wr.writerows(results)


if __name__ == "__main__":
    main()
