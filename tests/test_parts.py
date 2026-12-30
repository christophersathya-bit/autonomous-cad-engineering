"""Checks every part with build123d. FreeCAD is not needed.   Run:  python -m pytest"""
import math
import subprocess
import sys
from pathlib import Path

import pytest
from build123d import GeomType, import_step

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def diameters(part):
    return sorted({round(2 * f.radius, 3) for f in part.faces().filter_by(GeomType.CYLINDER)})


def test_spacer_ring():
    ring = import_step(EXAMPLES / "spacer_ring" / "spacer_ring.step")
    assert diameters(ring) == [8.4, 20.0]
    assert ring.volume == pytest.approx(math.pi / 4 * (20**2 - 8.4**2) * 6, abs=0.01)


def test_dome_is_exact():
    dome = import_step(EXAMPLES / "dome_mesh" / "dome.step")
    assert dome.volume == pytest.approx(2 / 3 * math.pi * 20**3, abs=0.01)


@pytest.mark.parametrize("name, triangles", [("1", 122), ("0.1", 1090), ("0.01", 10256)])
def test_dome_meshes(name, triangles):
    data = (EXAMPLES / "dome_mesh" / f"dome_{name}mm.stl").read_bytes()
    assert int.from_bytes(data[80:84], "little") == triangles
    assert len(data) == 84 + 50 * triangles


def test_cube(tmp_path):
    script = EXAMPLES / "test_cube" / "test_cube_with_tolerance.py"
    out = subprocess.run([sys.executable, str(script)], cwd=tmp_path, capture_output=True, text=True, check=True).stdout
    assert "PASS" in out


def test_cable_clip(tmp_path):
    subprocess.run([sys.executable, str(EXAMPLES / "cable_clip" / "cable_clip.py")], cwd=tmp_path, check=True)
    clip = import_step(tmp_path / "cable_clip.step")
    assert len(clip.solids()) == 1
    assert diameters(clip) == [4.3, 8.0, 12.0]
    assert clip.volume == pytest.approx(1591.18, abs=0.01)
