"""Checks every part with build123d. FreeCAD is not needed.   Run:  python -m pytest"""
import importlib.util
import math
import subprocess
import sys
from pathlib import Path

import pytest
from build123d import Align, Cylinder, GeomType, export_step, import_step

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


def load(folder, file=None):
    """import examples/<folder>/<file or folder>.py"""
    spec = importlib.util.spec_from_file_location(folder, EXAMPLES / folder / f"{file or folder}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_drawer_knob():
    m = load("drawer_knob")
    knob = m.make_knob()
    size = knob.bounding_box().size
    assert len(knob.solids()) == 1
    assert (size.X, size.Z) == pytest.approx((30, 25), abs=0.01)
    assert min(diameters(knob)) == 3.3
    assert knob.volume == pytest.approx(m.volume_by_hand(), abs=0.01)


@pytest.mark.parametrize("height", [60, 90, 120])
def test_door_hinge_follows_its_height(height):
    m = load("door_hinge")
    parts = m.make_hinge(height)
    assert [len(p.solids()) for p in parts] == [1, 1, 1]
    assert [p.bounding_box().size.Z for p in parts] == pytest.approx([height] * 3, abs=0.01)
    assert sum(m.overlaps(parts)) == pytest.approx(0, abs=1e-6)


def test_overlap_check_finds_a_collision():
    m = load("door_hinge")
    leaf_a, leaf_b, _ = m.make_hinge(60)
    thick_pin = Cylinder(4, 60, align=(Align.CENTER, Align.CENTER, Align.MIN))
    assert min(m.overlaps((leaf_a, leaf_b, thick_pin))[1:]) > 100


def test_shelf_bracket_rounds_only_the_inside_edge():
    m = load("shelf_bracket")
    sharp, bracket = m.sharp_bracket(), m.make_bracket()
    assert len(bracket.solids()) == 1
    assert len(bracket.faces()) == len(sharp.faces()) + 1
    assert bracket.volume - sharp.volume == pytest.approx((1 - math.pi / 4) * 10**2 * 30, abs=0.01)
    assert m.edge_number(m.sharp_bracket(False)) != m.edge_number(sharp)      # why edge numbers are not safe


@pytest.mark.parametrize("bolts", [4, 6, 8])
def test_pipe_flange(bolts):
    m = load("pipe_flange")
    flange = m.make_flange(bolts)
    holes = [f for f in flange.faces().filter_by(GeomType.CYLINDER) if round(2 * f.radius, 3) == 11]
    assert len(holes) == bolts
    assert flange.volume == pytest.approx(m.volume_by_hand(bolts), abs=0.01)
    assert m.space_between_holes(bolts) > 11


def test_pipe_clamp_meets_its_brief():
    m = load("pipe_clamp")
    halves = m.make_clamp()
    assert [len(h.solids()) for h in halves] == [1, 1]
    assert halves[0].volume == pytest.approx(halves[1].volume, abs=0.01)
    assert all(ok for *_, ok in m.check(halves))


def test_pipe_clamp_check_finds_a_wrong_part():
    m = load("pipe_clamp")
    wrong = m.make_clamp(m.BRIEF | {"pipe_hole": 25.4})
    assert not all(ok for *_, ok in m.check(wrong))


def test_hose_adapter_follows_the_house_rules(tmp_path):
    m = load("hose_adapter", "hose_adapter_v1")
    export_step(m.make_adapter(), str(tmp_path / "a.step"))
    part, sizes = m.measure(str(tmp_path / "a.step"))
    assert len(part.solids()) == 1
    assert sizes == [14, 19, 20, 25, 31]
    assert min(19 - 14, 25 - 20) / 2 >= m.MIN_WALL
    assert part.bounding_box().size.Z == pytest.approx(60, abs=0.01)


@pytest.mark.parametrize("third", [12, 18])
def test_tool_holder(third):
    m = load("tool_holder")
    holes = [(18, 12), (46, 12), (74, third), (102, 12)]
    holder = m.make_holder(holes)
    assert len(holder.solids()) == 1
    assert holder.volume == pytest.approx(m.volume_by_hand(holes), abs=0.01)


@pytest.mark.parametrize("leg", [14, 3])
def test_plant_stand(leg):
    m = load("plant_stand")
    stand = m.make_stand(leg)
    assert len(stand.solids()) == 1
    assert m.leg_widths(stand) == [leg]
    assert stand.bounding_box().size.Z == pytest.approx(68, abs=0.01)


def test_plate_inspection():
    m = load("adapter_plate")
    assert all(ok for *_, ok in m.inspect(m.make_plate()))
    failed = [what for what, *_, ok in m.inspect(m.make_plate_with_errors()) if not ok]
    assert failed == ["thickness", "hole at 40, 20"]


def test_belt_pulley():
    m = load("belt_pulley")
    pulley = m.make_pulley()
    assert len(pulley.solids()) == 1
    assert diameters(pulley) == [4.2, 10.0, 24.0, 60.0]
    assert pulley.bounding_box().size.Z == pytest.approx(22, abs=0.01)
    assert m.bore_is_right(pulley)
    wide = m.make_pulley(10.5)
    assert not m.bore_is_right(wide)
    assert 1 - wide.volume / pulley.volume < 0.005      # a volume test alone would not see it


def test_oil_reaches_both_outlets():
    m = load("oil_manifold")
    assert len(m.oil_spaces(m.make_block(m.SHORT))) == 2
    assert len(m.oil_spaces(m.make_block())) == 1


def test_shaft_fits():
    m = load("shaft_fits")
    assert [m.clearance(s) for s in m.SHAFTS.values()] == [(13, 43), (0, 24), (-32, -8)]
    bushing, shaft = m.make_pair()
    assert bushing.distance_to(shaft) == pytest.approx(0.006, abs=1e-5)
