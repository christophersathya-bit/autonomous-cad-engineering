"""A cable clip for a 7 mm cable, built in three steps (build123d). All sizes are in millimeters.
For another cable, change CABLE_HOLE and GAP."""
from build123d import *

CABLE_HOLE, WALL, WIDTH = 8, 2, 10            # ring
BASE_L, BASE_H, SINK = 40, 3, 1               # base
GAP, SCREW, SCREW_X = 5, 4.3, 14              # openings

outer = CABLE_HOLE / 2 + WALL
center = BASE_H + outer - SINK                # the ring sinks into the base
def rod(r): return Pos(0, 0, center) * Rotation(90, 0, 0) * Cylinder(r, WIDTH)

# step 1: the ring
ring = rod(outer) - rod(CABLE_HOLE / 2)
export_step(ring, "step_1_ring.step")

# step 2: the base, with the ring 1 mm deep in it
clip = Pos(0, 0, BASE_H / 2) * Box(BASE_L, WIDTH, BASE_H) + rod(outer) - rod(CABLE_HOLE / 2)
export_step(clip, "step_2_base.step")

# step 3: the gap and two screw holes
clip -= Pos(0, 0, center + outer / 2 + 1) * Box(GAP, WIDTH, outer + 2)
for x in (-SCREW_X, SCREW_X):
    clip -= Pos(x, 0, BASE_H / 2) * Cylinder(SCREW / 2, BASE_H)
export_step(clip, "cable_clip.step")
export_stl(clip, "cable_clip.stl")            # for a 3D printer: tell it "millimeters"

holes = sorted({round(2 * f.radius, 3) for f in clip.faces().filter_by(GeomType.CYLINDER)})
print("solids", len(clip.solids()), "(must be 1)")
print("round diameters", holes, "(screw, cable, outside)")
print("volume", round(clip.volume, 2), "mm3")
