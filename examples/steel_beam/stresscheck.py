"""A small stress check with FreeCAD's FEM tools: gmsh makes the mesh, CalculiX solves it."""
import contextlib, io, tempfile

import FreeCAD as App, Part, ObjectsFem
from femmesh.gmshtools import GmshTools
from femtools.ccxtools import FemToolsCcx


def end_face(shape, axis, side):
    """number of the flat face at one end of the part"""
    val = lambda f: getattr(f.CenterOfMass, axis)
    flat = [f for f in shape.Faces if abs(getattr(f.normalAt(0, 0), axis)) > .999]
    best = (min if side == "min" else max)(flat, key=val)
    return "Face%d" % (1 + [f.isSame(best) for f in shape.Faces].index(True))


def look():
    """show the whole part"""
    if App.GuiUp:
        import FreeCADGui as Gui
        view = Gui.ActiveDocument.ActiveView; view.viewIsometric(); view.fitAll(); Gui.updateGui()


def run(step, fixed=("x", "min"), push=("x", "max"), newton=100, mesh=5, show=True):
    """fix one end, push the other end down; returns (largest stress in MPa, way down in mm)"""
    doc = App.newDocument("Stress"); part = doc.addObject("Part::Feature", "Part"); part.Shape = Part.read(step); run.busy = True; look()
    an = ObjectsFem.makeAnalysis(doc, "Analysis"); solver = ObjectsFem.makeSolverCalculiXCcxTools(doc)
    solver.GeometricalNonlinearity = "linear"; solver.SplitInputWriter = False; an.addObject(solver)
    mat = ObjectsFem.makeMaterialSolid(doc, "Steel"); m = mat.Material
    m.update(Name="Steel", YoungsModulus="210000 MPa", PoissonRatio="0.30", Density="7850 kg/m^3"); mat.Material = m; an.addObject(mat)
    fix = ObjectsFem.makeConstraintFixed(doc, "Fixed"); fix.References = [(part, end_face(part.Shape, *fixed))]; an.addObject(fix)
    edge = Part.makeLine((0, 0, 0), (0, 0, -10)); ref = doc.addObject("Part::Feature", "Down"); ref.Shape = edge
    force = ObjectsFem.makeConstraintForce(doc, "Force"); force.References = [(part, end_face(part.Shape, *push))]
    force.Force = "%g N" % newton; force.Direction = (ref, ["Edge1"]); an.addObject(force); doc.recompute()
    grid = ObjectsFem.makeMeshGmsh(doc, "Mesh"); grid.Shape = part; grid.CharacteristicLengthMax = "%g mm" % mesh; grid.ElementOrder = "2nd"
    an.addObject(grid); doc.recompute(); GmshTools(grid).create_mesh()
    fea = FemToolsCcx(an, solver); fea.update_objects(); fea.setup_working_dir(tempfile.mkdtemp()); fea.setup_ccx()
    with contextlib.redirect_stdout(io.StringIO()):
        fea.write_inp_file(); fea.ccx_run(); fea.load_results()
    res = [o for o in doc.Objects if o.isDerivedFrom("Fem::FemResultObject")][0]
    out = round(max(res.vonMises), 1), round(-min(v.z for v in res.DisplacementVectors), 3)
    if show and App.GuiUp:
        ref.ViewObject.hide(); part.ViewObject.hide(); fix.ViewObject.hide(); force.ViewObject.hide()
        grid.ViewObject.hide(); colours = doc.addObject("Fem::FemPostPipeline", "Colours"); an.addObject(colours); colours.load(res)
        v = colours.ViewObject; v.DisplayMode = "Surface"; v.Field = "von Mises Stress"; doc.recompute(); look()
    run.last, run.busy = (res, grid), False
    return out
