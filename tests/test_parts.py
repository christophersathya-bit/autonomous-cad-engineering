"""Checks every part with build123d. FreeCAD is not needed.   Run:  python -m pytest"""
import csv
import importlib.util
import itertools
import math
import os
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


def run(folder, file=None, cwd=None):
    """run examples/<folder>/<file or folder>.py in a temporary folder and return its text"""
    script = EXAMPLES / folder / f"{file or folder}.py"
    return subprocess.run([sys.executable, str(script)], cwd=cwd, capture_output=True, text=True, encoding="utf-8", check=True, env=os.environ | {"PYTHONIOENCODING": "utf-8"}).stdout


def overlaps(solids):
    """number of pairs that share material"""
    return sum(1 for a, b in itertools.combinations(solids, 2) if (common := a & b) and common.volume > 0.001)


def test_bearing_cap_matches_the_drawing():
    m = load("bearing_cap")
    assert all(ok for *_, ok in m.compare(m.make_cap()))
    assert not all(ok for *_, ok in m.compare(m.make_cap(m.DRAWING | {"seat depth": 13})))


def test_phone_stand_estimate():
    m = load("phone_stand")
    error = {what: percent for what, _, _, percent in m.compare(m.make_stand())}
    assert abs(error["width"]) <= 2 and error["slot"] == 0      # near the coin
    assert error["height"] == 19                                # far away from it


def test_motor_mount_moves_only_the_holes():
    m = load("motor_mount")
    before = import_step(EXAMPLES / "motor_mount" / "motor_mount.step")
    after = m.move_holes(before)
    assert {round(abs(f.axis_of_rotation.position.X), 3) for f in m.holes(after)} == {18.0}
    assert after.volume == pytest.approx(before.volume, abs=0.01)
    assert m.changed_outside_holes(before, after) == pytest.approx(0, abs=0.001)


def test_worn_knob():
    m = load("worn_knob")
    knob, points = m.make_knob(), m.scan_points()
    assert len(knob.solids()) == 1
    assert m.middle_error(knob, points) < 0.05
    assert m.worn_by(points) == pytest.approx(0.66, abs=0.01)


def test_desk_lamp():
    m = load("desk_lamp")
    lamp = m.make_lamp(**m.READING)
    joint = lamp[5].center()
    assert (joint.X, joint.Z) == pytest.approx(m.head_joint_by_hand(**m.READING), abs=0.01)
    assert m.light_goes_down(lamp)
    assert not m.light_goes_down(m.make_lamp(**m.READING, shade_down=False))


@pytest.mark.parametrize("angle", [0, 10, 40, 70])
def test_scissor_lift(angle):
    m = load("scissor_lift")
    _, collisions, gap, box = m.check_pose(angle)
    assert collisions == []
    assert gap == pytest.approx(1, abs=0.001)
    assert box.max.Z == pytest.approx(34 + 180 * math.sin(math.radians(angle)), abs=0.01)


def test_scissor_lift_cannot_start_at_zero():
    m = load("scissor_lift")
    assert m.push_needed(45) == pytest.approx(1)
    assert m.push_needed(10) == pytest.approx(5.67, abs=0.01)
    assert m.push_needed(0) == float("inf")


def test_pillow_block(tmp_path):
    assert "120 pairs, 0 clashes" in run("pillow_block", cwd=tmp_path)
    solids = import_step(tmp_path / "pillow_block.step").solids()
    assert len(solids) == 16
    assert solids[1].center().Z == pytest.approx(35, abs=0.01)


def test_caster_wheel_turns_when_the_nut_is_tight():
    m = load("caster_wheel")
    good, clamped = m.make_caster(), m.make_caster(with_tube=False)
    assert overlaps([p for _, _, p, _ in good]) == overlaps([p for _, _, p, _ in clamped]) == 0     # this test sees no difference
    assert m.wheel_can_turn(good) and not m.wheel_can_turn(clamped)
    assert sum(mass for *_, mass in m.parts_list(clamped)) == pytest.approx(405.4, abs=0.2)


def test_headphone_hanger_needs_no_support(tmp_path):
    text = run("headphone_hanger", cwd=tmp_path)
    assert "violations: 0" in text and "Overhang check PASSED" in text


def test_sheet_tray(tmp_path):
    text = run("sheet_tray", cwd=tmp_path)
    assert "170.168 x 130.168" in text
    tray = import_step(tmp_path / "sheet_tray.step")
    assert tray.volume == pytest.approx(28960.14, abs=0.01)
    dxf = (tmp_path / "sheet_tray_flat.dxf").read_text(encoding="utf-8", errors="replace")
    assert "OUTLINE" in dxf and "BEND" in dxf


def test_steel_beam_by_hand():
    m = load("steel_beam")
    assert m.by_hand() == pytest.approx((60, 3.917, 0.762), abs=0.001)
    assert m.by_hand(height=5)[0] == pytest.approx(240)
    sharp, rounded = m.make_angle(), m.make_angle(6)
    assert rounded.volume - sharp.volume == pytest.approx((1 - math.pi / 4) * 6**2 * 30, abs=0.01)


def test_valve_body(tmp_path):
    run("valve_body", cwd=tmp_path)
    valve = import_step(tmp_path / "valve_body.step")
    assert diameters(valve) == [6.5, 10.0, 16.0]
    big, *_, small = sorted(valve.faces().filter_by(GeomType.CYLINDER), key=lambda f: -f.radius)
    assert big.distance_to(small) == pytest.approx(2.75, abs=0.001)
    assert "<svg" in (tmp_path / "valve_body_drawing.svg").read_text(encoding="utf-8")


def test_quick_clamp():
    first = import_step(EXAMPLES / "quick_clamp" / "quick_clamp_first.step").solids()
    tube = Cylinder(12.5, 30)
    assert min(half.distance_to(tube) for half in first[:2]) == pytest.approx(0.2, abs=0.001)      # loose: this one cannot hold a tube
    m = load("quick_clamp")
    for state in ("closed", "open"):
        parts = list(m.build_parts(state).values())
        assert len(parts) == 7 and all(p.is_valid for p in parts) and overlaps(parts) == 0
    assert m.closure_needed(25) == pytest.approx(1.06, abs=0.01)


def test_drone_arm_search(monkeypatch):
    monkeypatch.syspath_prepend(EXAMPLES / "drone_arm")
    m = load("drone_arm", "lightest")
    found = m.search()
    assert len(found) == 1784
    assert found[0][:3] == (13.7, 12.0, 0.8)
    assert m.search(move=2)[0][:3] == (11.2, 10.0, 0.8)
    arm = load("drone_arm").make_tube(12, 0.8)
    assert arm.volume * 2.70 / 1000 == pytest.approx(13.68, abs=0.01)


def test_pipe_saddles_refuse_the_wrong_row():
    m = load("pipe_saddles")
    rows = list(csv.DictReader(open(EXAMPLES / "pipe_saddles" / "saddles.csv", newline="")))
    made = []
    for row in rows:
        size = {k: float(v) for k, v in row.items() if k != "name"}
        if m.check_row(size):
            continue
        part, *rest = m.build(*(size[k] for k in ("pipe_outside", "width", "wall", "screw")))
        _, failed = m.test(part, *(size[k] for k in ("pipe_outside", "width", "wall", "screw")), *rest)
        assert failed == []
        made.append(row["name"])
    assert len(made) == 19 and "saddle_12" not in made


def test_bench_vise():
    m = load("bench_vise", "vise")
    for opening in (0, 25, 50):
        body, jaw, *_ = parts = m.make_assembly(opening).children
        assert jaw.bounding_box().min.X - body.bounding_box().min.X == pytest.approx(15 + opening, abs=0.001)
        assert overlaps([s for p in parts for s in p.solids()]) == 0


def test_servo_gripper():
    m = load("servo_gripper", "gripper")
    assert m.gap(0) == pytest.approx(0, abs=0.01)
    assert m.gap(m.angle_for_gap(40)) == pytest.approx(40, abs=0.01)
    assert m.angle_for_gap(40) == pytest.approx(27.74, abs=0.01)


@pytest.mark.parametrize("place", [-75, 75])
def test_linear_stage(place):
    m = load("linear_stage", "stage")
    parts = m.build(place)
    assert not m.interference(parts)
