"""Valve body: model (valve.step) + workshop drawing (drawing.svg).

Model frame (mm): origin at the corner where datums A, B, C meet.
  X = length 0..60  (datum C = end face X=0)
  Y = width  0..40  (datum B = front face Y=0)
  Z = height 0..40  (datum A = bottom face Z=0, the mounting face)
"""
import html
import math
import warnings

from build123d import (Align, Box, Compound, Cylinder, GeomType, Pos, Rot,
                       export_step)

warnings.filterwarnings("ignore", category=DeprecationWarning)

# ---------------------------------------------------------------- parameters
L, W, H = 60.0, 40.0, 40.0
BORE_D = 16.0                       # through, along X
BORE_Y, BORE_Z = W / 2, H / 2
PORT_D = 10.0                       # from top, breaks into the bore
PORT_X, PORT_Y = L / 2, W / 2
PORT_DEPTH = H - BORE_Z             # down to the bore axis -> fully open into bore
MH_D = 6.5                          # 2x mounting holes, through along Z
MH = [(10.0, 6.0), (50.0, 34.0)]    # (X, Y) - diagonal, point-symmetric
POS_TOL = 0.2

# ---------------------------------------------------------------- model
body = Box(L, W, H, align=Align.MIN)
body -= Pos(0, BORE_Y, BORE_Z) * Rot(0, 90, 0) * Cylinder(
    BORE_D / 2, L, align=(Align.CENTER, Align.CENTER, Align.MIN))
body -= Pos(PORT_X, PORT_Y, H - PORT_DEPTH) * Cylinder(
    PORT_D / 2, PORT_DEPTH, align=(Align.CENTER, Align.CENTER, Align.MIN))
for x, y in MH:
    body -= Pos(x, y, 0) * Cylinder(
        MH_D / 2, H, align=(Align.CENTER, Align.CENTER, Align.MIN))

assert body.is_valid
export_step(body, "valve_body.step")
print(f"volume {body.volume:.1f} mm^3, faces {len(body.faces())}")

# ---------------------------------------------------------------- views
S = 2.0                             # drawing scale 2:1
CTR = (L / 2, W / 2, H / 2)
# name: (camera, up, page origin of view centre, model->view-local mapping)
VIEWS = {
    "front": ((L / 2, -1000, H / 2), (0, 0, 1), (130, 195),
              lambda X, Y, Z: (X - L / 2, Z - H / 2)),
    "top":   ((L / 2, W / 2, 1000), (0, 1, 0), (130, 100),
              lambda X, Y, Z: (X - L / 2, Y - W / 2)),
    "right": ((1000, W / 2, H / 2), (0, 0, 1), (285, 195),
              lambda X, Y, Z: (Y - W / 2, Z - H / 2)),
}


def page(view, X=None, Y=None, Z=None):
    """Model point -> page (mm, SVG y down). Unused axes may be None."""
    _, _, (ox, oy), f = VIEWS[view]
    u, v = f(X or 0, Y or 0, Z or 0)
    return ox + S * u, oy - S * v


def edge_path(edge, ox, oy):
    if edge.geom_type == GeomType.LINE:
        pts = [edge.position_at(0), edge.position_at(1)]
    else:
        n = max(8, int(edge.length * S / 1.5))
        pts = [edge.position_at(i / n) for i in range(n + 1)]
    return "M" + " L".join(f"{ox + S * p.X:.3f},{oy - S * p.Y:.3f}" for p in pts)


svg = []
add = svg.append

for name, (cam, up, (ox, oy), _) in VIEWS.items():
    vis, hid = body.project_to_viewport(cam, up, look_at=CTR)
    for e in hid:
        add(f'<path class="hid" d="{edge_path(e, ox, oy)}"/>')
    for e in vis:
        add(f'<path class="vis" d="{edge_path(e, ox, oy)}"/>')

# ---------------------------------------------------------------- helpers
TXT = 3.5      # text height on paper
ARR = 3.0      # arrow length


def line(x1, y1, x2, y2, cls="thin"):
    add(f'<line class="{cls}" x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}"/>')


def text(x, y, s, anchor="middle", rot=0, size=TXT, cls="t"):
    tr = f' transform="rotate({rot} {x:.3f} {y:.3f})"' if rot else ""
    add(f'<text class="{cls}" x="{x:.3f}" y="{y:.3f}" font-size="{size}" '
        f'text-anchor="{anchor}"{tr}>{s}</text>')


def arrow(x, y, ang):
    """Filled arrowhead with tip at (x,y) pointing in direction ang (rad)."""
    a1, a2 = ang + math.pi - 0.17, ang + math.pi + 0.17
    add(f'<path class="arr" d="M{x:.3f},{y:.3f} L{x + ARR * math.cos(a1):.3f},'
        f'{y + ARR * math.sin(a1):.3f} L{x + ARR * math.cos(a2):.3f},'
        f'{y + ARR * math.sin(a2):.3f} Z"/>')


def text_w(s, size=TXT):
    return 0.62 * size * len(html.unescape(s))


def basic_box(x, y, s, vertical=False):
    """Frame for a theoretically exact dimension, drawn behind its text."""
    w, h = text_w(s) + 1.6, TXT + 1.8
    if vertical:   # text rotated -90 with baseline on x
        add(f'<rect class="thin" x="{x - TXT - 0.9:.3f}" y="{y - w / 2:.3f}" '
            f'width="{h:.3f}" height="{w:.3f}" fill="white"/>')
    else:
        add(f'<rect class="thin" x="{x - w / 2:.3f}" y="{y - TXT - 0.9:.3f}" '
            f'width="{w:.3f}" height="{h:.3f}" fill="white"/>')


def hdim(x1, x2, y_feat1, y_feat2, y_dim, label, basic=False):
    """Horizontal dimension between page x1,x2; extension lines from feature y's."""
    for x, yf in ((x1, y_feat1), (x2, y_feat2)):
        d = 1 if y_dim > yf else -1
        line(x, yf + d * 1.5, x, y_dim + d * 2)
    line(x1, y_dim, x2, y_dim)
    arrow(x1, y_dim, math.pi)
    arrow(x2, y_dim, 0)
    tx, ty = (x1 + x2) / 2, y_dim - 1.2
    if basic:
        basic_box(tx, ty, label)
    text(tx, ty, label)


def vdim(y1, y2, x_feat1, x_feat2, x_dim, label, basic=False):
    """Vertical dimension between page y1,y2; text rotated, read from right."""
    for y, xf in ((y1, x_feat1), (y2, x_feat2)):
        d = 1 if x_dim > xf else -1
        line(xf + d * 1.5, y, x_dim + d * 2, y)
    line(x_dim, y1, x_dim, y2)
    arrow(x_dim, min(y1, y2), -math.pi / 2)
    arrow(x_dim, max(y1, y2), math.pi / 2)
    tx, ty = x_dim - 1.2, (y1 + y2) / 2
    if basic:
        basic_box(tx, ty, label, vertical=True)
    text(tx, ty, label, rot=-90)


def leader(px, py, ang_deg, r, length, shelf, label, right=True):
    """Leader to a circle of page radius r at centre (px,py)."""
    a = math.radians(ang_deg)
    tipx, tipy = px + r * math.cos(a), py - r * math.sin(a)
    ex, ey = px + (r + length) * math.cos(a), py - (r + length) * math.sin(a)
    line(tipx, tipy, ex, ey)
    arrow(tipx, tipy, math.atan2(tipy - ey, tipx - ex))
    sx = ex + (shelf if right else -shelf)
    line(ex, ey, sx, ey)
    return ex, ey, sx


def centre_mark(cx, cy, r):
    e = r + 3
    line(cx - e, cy, cx + e, cy, "ctr")
    line(cx, cy - e, cx, cy + e, "ctr")


def datum(x, y, letter, direction):
    """Datum feature symbol: filled triangle on the feature at (x,y), box offset."""
    dx, dy = {"down": (0, 1), "up": (0, -1), "left": (-1, 0), "right": (1, 0)}[direction]
    px, py = -dy, dx
    t = 2.2
    add(f'<path class="arr" d="M{x + px * t:.3f},{y + py * t:.3f} L{x - px * t:.3f},'
        f'{y - py * t:.3f} L{x + dx * t * 1.6:.3f},{y + dy * t * 1.6:.3f} Z"/>')
    bx, by = x + dx * 9, y + dy * 9
    line(x + dx * t * 1.6, y + dy * t * 1.6, bx, by)
    s = 7
    cx, cy = bx + dx * s / 2, by + dy * s / 2
    add(f'<rect class="thin" x="{cx - s / 2:.3f}" y="{cy - s / 2:.3f}" width="{s}" '
        f'height="{s}" fill="white"/>')
    text(cx, cy + TXT / 2 - 0.3, letter, cls="tb")


def fcf(x, y, cells):
    """Feature control frame; top-left at (x,y). cells: list of strings."""
    h = 7
    cx = x
    for c in cells:
        w = max(7, text_w(c) + 3)
        add(f'<rect class="thin" x="{cx:.3f}" y="{y:.3f}" width="{w:.3f}" '
            f'height="{h}" fill="white"/>')
        text(cx + w / 2, y + h / 2 + TXT / 2 - 0.3, c)
        cx += w
    return cx


# ---------------------------------------------------------------- centre lines
# front view (X-Z)
x0, _ = page("front", X=0, Z=BORE_Z)
x1, yb = page("front", X=L, Z=BORE_Z)
line(x0 - 4, yb, x1 + 4, yb, "ctr")
for xm in [PORT_X] + [m[0] for m in MH]:
    xp, ytop = page("front", X=xm, Z=H)
    _, ybot = page("front", X=xm, Z=0 if xm != PORT_X else BORE_Z - 2)
    line(xp, ytop - 4, xp, ybot + (4 if xm != PORT_X else 0), "ctr")
# top view (X-Y)
x0, yb = page("top", X=0, Y=BORE_Y)
x1, _ = page("top", X=L, Y=BORE_Y)
line(x0 - 4, yb, x1 + 4, yb, "ctr")
for (xm, ym), d in [((PORT_X, PORT_Y), PORT_D)] + [(m, MH_D) for m in MH]:
    cx, cy = page("top", X=xm, Y=ym)
    centre_mark(cx, cy, S * d / 2)
# right view (Y-Z)
cx, cy = page("right", Y=BORE_Y, Z=BORE_Z)
centre_mark(cx, cy, S * BORE_D / 2)
for ym in [PORT_Y] + [m[1] for m in MH]:
    xp, ytop = page("right", Y=ym, Z=H)
    _, ybot = page("right", Y=ym, Z=0)
    if ym == PORT_Y:
        line(xp, ytop - 4, xp, ytop + S * 14, "ctr")
    else:
        line(xp, ytop - 4, xp, ybot + 4, "ctr")

# ---------------------------------------------------------------- dimensions
# FRONT VIEW: overall length, height
fx0, fyb = page("front", X=0, Z=0)
fx1, fyt = page("front", X=L, Z=H)
hdim(fx0, fx1, fyb, fyb, fyb + 14, "60")
vdim(fyt, fyb, fx1, fx1, fx1 + 12, "40")

# TOP VIEW: width 40, port location 30 / 20, hole pattern basic dims
tx0, tyf = page("top", X=0, Y=0)       # front edge (datum B) at bottom
tx1, tyb = page("top", X=L, Y=W)
vdim(tyb, tyf, tx1, tx1, tx1 + 12, "40")

# hole positions: baseline dims from C (X, above the view) and B (Y, left)
h1x, h1y = page("top", X=MH[0][0], Y=MH[0][1])
h2x, h2y = page("top", X=MH[1][0], Y=MH[1][1])
px_, py_ = page("top", X=PORT_X, Y=PORT_Y)
hdim(tx0, h1x, tyb, h1y - S * MH_D / 2 - 2, tyb - 8, "10", basic=True)
hdim(tx0, px_, tyb, py_ - S * PORT_D / 2 - 2, tyb - 16, "30")
hdim(tx0, h2x, tyb, h2y - S * MH_D / 2 - 2, tyb - 24, "50", basic=True)
vdim(h1y, tyf, h1x - S * MH_D / 2 - 2, tx0, tx0 - 10, "6", basic=True)
vdim(py_, tyf, px_ - S * PORT_D / 2 - 2, tx0, tx0 - 20, "20")
vdim(h2y, tyf, h2x - S * MH_D / 2 - 2, tx0, tx0 - 30, "34", basic=True)

# port callout (text sits in the gap between top and front view)
ex, ey, sx = leader(px_, py_, -50, S * PORT_D / 2, 50, 36, "")
text(ex + 1, ey - 1.5, "&#8960;10 TO BORE &#8960;16", anchor="start")

# mounting hole callout + the position tolerance (one FCF for the 2X pattern)
ex, ey, sx = leader(h2x, h2y, 35, S * MH_D / 2, 40, 30, "")
text(ex + 1, ey - 1.5, "2X &#8960;6.5 THRU", anchor="start")
fcf(ex + 1, ey + 1.5, ["&#8982;", f"&#8960;{POS_TOL:g} &#9410;", "A", "B", "C"])

# datums. A: bottom face, on an extension line left of the front view.
#         C: end face X=0, left edge of front view.
#         B: front face Y=0, left edge of right view.
line(fx0 - 1.5, fyb, fx0 - 16, fyb)
datum(fx0 - 9, fyb, "A", "down")
datum(fx0, page("front", Z=30)[1], "C", "left")
rx0, ryb = page("right", Y=0, Z=0)
rx1, ryt = page("right", Y=W, Z=H)
datum(rx0, page("right", Z=32)[1], "B", "left")

# RIGHT VIEW: bore diameter and location from A and B
bx, by = page("right", Y=BORE_Y, Z=BORE_Z)
hdim(rx0, bx, ryt, ryt, ryt - 10, "20")
vdim(by, ryb, bx + S * BORE_D / 2 + 4, rx1, rx1 + 12, "20")
ex, ey, sx = leader(bx, by, 30, S * BORE_D / 2, 30, 26, "")
text(ex + 1, ey - 1.5, "&#8960;16 THRU", anchor="start")

# view labels
for name, lab in (("front", "FRONT"), ("top", "TOP"), ("right", "RIGHT SIDE")):
    _, _, (ox, oy), _ = VIEWS[name]
    half_h = S * (W if name == "top" else H) / 2
    yl = oy + half_h + {"front": 24, "top": 7, "right": 10}[name]
    text(ox, yl, lab, size=3.5, cls="tb")

# ---------------------------------------------------------------- notes + title
notes = [
    "NOTES:",
    "1. DIMENSIONS IN MILLIMETRES. DO NOT SCALE DRAWING.",
    "2. INTERPRET PER ISO 1101 / ISO 5459 (GPS).",
    "3. UNTOLERANCED DIMENSIONS: ISO 2768-mK.",
    "4. BOXED DIMENSIONS ARE THEORETICALLY EXACT (TED).",
    "5. &#8960;10 PORT DRILLED FROM TOP UNTIL FULLY OPEN INTO &#8960;16 BORE.",
    "6. REMOVE ALL BURRS AND SHARP EDGES; DEBURR BORE/PORT INTERSECTION.",
    "7. MATERIAL: ________   FINISH: ________",
]
for i, n in enumerate(notes):
    text(240, 88 + i * 6, n, anchor="start", size=3.2, cls="tb" if i == 0 else "t")

# title block (bottom right, inside the 10 mm border)
TBX, TBY, TBW, TBH = 260, 252, 150, 35
C1, C2, R1, R2 = 75, 112, 12, 23.5
add(f'<rect class="vis" x="{TBX}" y="{TBY}" width="{TBW}" height="{TBH}" fill="none"/>')
for yy in (TBY + R1, TBY + R2):
    line(TBX, yy, TBX + TBW, yy, "vis")
line(TBX + C1, TBY + R1, TBX + C1, TBY + TBH, "vis")
line(TBX + C2, TBY + R1, TBX + C2, TBY + TBH, "vis")
text(TBX + 3, TBY + 8.5, "VALVE BODY", anchor="start", size=5, cls="tb")
text(TBX + TBW - 3, TBY + 8.5, "DWG VB-001  REV A", anchor="end", size=3.2)
for r in (R1, R2):
    for c, (lab, val) in zip((0, C1, C2), {
            R1: [("MATERIAL", "see note 7"), ("SCALE", "2:1"), ("SHEET", "A3  1/1")],
            R2: [("UNITS", "mm"), ("PROJECTION", "THIRD ANGLE"), ("DATE", "2026-12-30")],
    }[r]):
        text(TBX + c + 2, TBY + r + 4, lab, anchor="start", size=2.2)
        text(TBX + c + 2, TBY + r + 9.5, val, anchor="start", size=3.2)

# ---------------------------------------------------------------- write SVG
PW, PH = 420, 297
head = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{PW}mm" height="{PH}mm" viewBox="0 0 {PW} {PH}">
<style>
 .vis {{ stroke:#000; stroke-width:0.5; fill:none; stroke-linecap:round; }}
 .hid {{ stroke:#000; stroke-width:0.25; fill:none; stroke-dasharray:3 1.5; }}
 .ctr {{ stroke:#000; stroke-width:0.18; fill:none; stroke-dasharray:8 1.5 1.5 1.5; }}
 .thin {{ stroke:#000; stroke-width:0.18; }}
 .arr {{ fill:#000; stroke:none; }}
 .t, .tb {{ font-family: 'DejaVu Sans', 'Segoe UI Symbol', Arial, sans-serif; fill:#000; }}
 .tb {{ font-weight:bold; }}
</style>
<rect x="0" y="0" width="{PW}" height="{PH}" fill="white"/>
<rect class="vis" x="10" y="10" width="{PW - 20}" height="{PH - 20}" fill="none"/>
"""
with open("valve_body_drawing.svg", "w", encoding="utf-8") as fh:
    fh.write(head + "\n".join(svg) + "\n</svg>\n")
print("wrote valve_body.step, valve_body_drawing.svg")
