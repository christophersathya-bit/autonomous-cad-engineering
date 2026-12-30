"""Spacer ring that measures itself. Run in FreeCAD. All sizes are in millimeters."""
import FreeCAD, Part

OUTER, HOLE, THICK = 20.0, 8.4, 6.0          # what we asked for
ring = Part.makeCylinder(OUTER / 2, THICK).cut(Part.makeCylinder(HOLE / 2, THICK))
FreeCAD.ActiveDocument or FreeCAD.newDocument("SpacerRing")
Part.show(ring, "Ring_checked")

# measure the part itself: the diameters come from its round faces
d = sorted(2 * f.Surface.Radius for f in ring.Faces if isinstance(f.Surface, Part.Cylinder))
measured = {"hole": (HOLE, d[0]), "outer diameter": (OUTER, d[-1]), "thickness": (THICK, ring.BoundBox.ZLength)}
for name, (need, got) in measured.items():
    print(f"{name:15} required {need:6.2f}  measured {got:6.2f}  {'PASS' if abs(need - got) < 0.001 else 'FAIL'}")
print(f"volume          {ring.Volume:.2f} mm3   (by hand: 1552.45)")
