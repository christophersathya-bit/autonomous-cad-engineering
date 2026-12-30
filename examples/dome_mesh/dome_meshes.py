"""One dome, one exact STEP file and three STL meshes. Run in FreeCAD. All sizes are in millimeters.
Change FOLDER if you want the files somewhere else."""
import math, os
import FreeCAD, Part, MeshPart

FOLDER = os.path.join(os.path.expanduser("~"), "dome_files")
os.makedirs(FOLDER, exist_ok=True)
R = 20.0
dome = Part.makeSphere(R, FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 0, 90, 360)
exact = 2 / 3 * math.pi * R ** 3
step = os.path.join(FOLDER, "dome.step"); dome.exportStep(step)
print(f"STEP            exact        width {2 * R:.3f}  volume {dome.Volume:.2f}  {os.path.getsize(step) / 1000:.1f} kB")
for deviation in (1.0, 0.1, 0.01):
    mesh = MeshPart.meshFromShape(Shape=dome, LinearDeflection=deviation, AngularDeflection=1.0, Relative=False)
    f = os.path.join(FOLDER, f"dome_{deviation:g}mm.stl"); mesh.write(f)
    print(f"STL {deviation:<5g} mm  {mesh.CountFacets:6d} triangles  width {mesh.BoundBox.XLength:.3f}  volume lost {100 * (1 - mesh.Volume / exact):.2f} %  {os.path.getsize(f) / 1000:.1f} kB")
