"""Spacer ring with a typical mistake, made on purpose. Run in FreeCAD (Macro > open > run, or the Python console).
makeCylinder expects a RADIUS, but these numbers are diameters. The ring comes out twice as wide."""
import FreeCAD, Part
ring = Part.makeCylinder(20, 6)
hole = Part.makeCylinder(8.4, 6)
FreeCAD.ActiveDocument or FreeCAD.newDocument("SpacerRing")
Part.show(ring.cut(hole), "Ring_wrong")
