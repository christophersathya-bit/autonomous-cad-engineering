"""Folded sheet-metal tray (open corners) + flat pattern.  Units: mm.

Inside dimensions 120 x 80, inside wall height 25, t = 1.5,
inside bend radius 2, K-factor 0.4, four 90 deg bends, open corners.
"""
import math
from build123d import (
    Box, Cylinder, Pos, Rot, Line, Polyline, ExportDXF, Unit, LineType,
    export_step, Compound,
)

# ---------------- parameters ----------------
T = 1.5          # thickness
IN_X, IN_Y = 120.0, 80.0   # inside length / width
H = 25.0         # inside wall height (inside face of base -> top of wall)
RI = 2.0         # inside bend radius
K = 0.4          # K-factor
ANG = math.pi / 2

# ---------------- flat-pattern math ----------------
BA = ANG * (RI + K * T)          # bend allowance (arc length on neutral axis)
OSSB = RI + T                    # outside setback for 90 deg
BD = 2 * OSSB - BA               # bend deduction
base_x = IN_X - 2 * RI           # flat (straight) part of base
base_y = IN_Y - 2 * RI
wall = H - RI                    # straight part of each wall
flange = BA + wall               # what each side adds beyond the base flat
flat_x = base_x + 2 * flange
flat_y = base_y + 2 * flange

# ---------------- folded 3-D part ----------------
# Inside face of base at z = 0, part centred on origin.
a, b = base_x / 2, base_y / 2
RO = RI + T

base = Pos(0, 0, -T / 2) * Box(base_x, base_y, T)

def bend_and_wall(length):
    """Bend + wall along the +X edge for a base edge of given length (along Y)."""
    ring = Cylinder(RO, length) - Cylinder(RI, length + 1)
    ring = Rot(90, 0, 0) * ring                         # axis along Y
    quad = Pos(RO / 2, 0, -RO / 2) * Box(RO, length + 2, RO)  # +x / -z quadrant
    bend = Pos(0, 0, RI) * (ring & quad)
    w = Pos(RI + T / 2, 0, RI + wall / 2) * Box(T, length, wall)
    return bend + w

side_x = bend_and_wall(base_y)   # walls on the +/-X ends (length 76)
side_y = bend_and_wall(base_x)   # walls on the +/-Y sides (length 116)

tray = (
    base
    + Pos(a, 0, 0) * side_x
    + Pos(-a, 0, 0) * Rot(0, 0, 180) * side_x
    + Pos(0, b, 0) * Rot(0, 0, 90) * side_y
    + Pos(0, -b, 0) * Rot(0, 0, -90) * side_y
)
export_step(tray, "sheet_tray.step")

# ---------------- flat pattern DXF ----------------
L = flange
outline = Polyline(
    (-a, -b - L), (a, -b - L), (a, -b), (a + L, -b), (a + L, b), (a, b),
    (a, b + L), (-a, b + L), (-a, b), (-a - L, b), (-a - L, -b), (-a, -b),
    close=True,
)
c = BA / 2   # bend centre-line sits mid-way across the bend allowance
bend_lines = [
    Line((a + c, -b), (a + c, b)),
    Line((-a - c, -b), (-a - c, b)),
    Line((-a, b + c), (a, b + c)),
    Line((-a, -b - c), (a, -b - c)),
]
dxf = ExportDXF(unit=Unit.MM)
dxf.add_layer("OUTLINE", color=7)
dxf.add_layer("BEND", color=1, line_type=LineType.DASHED)
dxf.add_shape(outline, layer="OUTLINE")
dxf.add_shape(bend_lines, layer="BEND")
dxf.write("sheet_tray_flat.dxf")

# ---------------- report ----------------
flat_area = flat_x * flat_y - 4 * L * L
v_flat = flat_area * T
v_fold = tray.volume
bb = tray.bounding_box()
print(f"Bend allowance BA       = {BA:.4f}")
print(f"Bend deduction BD       = {BD:.4f}")
print(f"Flange beyond base flat = {L:.4f}  (BA {BA:.4f} + wall {wall:.1f})")
print(f"Flat blank overall      = {flat_x:.3f} x {flat_y:.3f}")
print(f"Corner notches          = 4 x {L:.3f} x {L:.3f}")
print(f"Check via BD: {IN_X+2*T:.1f}+2*{H+T:.1f}-4*... -> "
      f"{(IN_X+2*T) + 2*(H+T) - 2*BD:.3f} x {(IN_Y+2*T) + 2*(H+T) - 2*BD:.3f}")
print(f"Folded bbox             = {bb.size.X:.3f} x {bb.size.Y:.3f} x {bb.size.Z:.3f}")
print(f"Folded volume           = {v_fold:.2f} mm^3  (valid={tray.is_valid}, solids={len(tray.solids())})")
print(f"Flat volume (A*t)       = {v_flat:.2f} mm^3")
print(f"Difference              = {v_fold - v_flat:+.2f} mm^3 ({(v_fold - v_flat) / v_flat * 100:+.3f} %)")
bend_vol = (ANG / 2) * (RO**2 - RI**2)
print(f"Per mm of bend: folded {bend_vol:.4f} vs flat BA*t {BA*T:.4f} mm^3/mm; "
      f"total bend length {2*(base_x+base_y):.0f} -> {(bend_vol - BA*T)*2*(base_x+base_y):+.2f} mm^3")
