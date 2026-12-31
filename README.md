# Autonomous CAD Engineering

CAD parts written as Python code, for work with AI agents. Every part is measured before anyone trusts it.

An agent can write CAD code in seconds, and the picture can look perfect while the size is wrong. These examples show how to catch that: give each part a goal with numbers, measure the result, and let a test say pass or fail.

<p>
<img src="images/cable_clip.png" width="45%" alt="Cable clip with two screw holes">
<img src="images/dome_coarse.png" width="45%" alt="Dome saved as a coarse triangle mesh">
<img src="images/door_hinge.png" width="45%" alt="Door hinge with two leaves and a pin">
<img src="images/pipe_flange.png" width="45%" alt="Pipe flange with six bolt holes">
<img src="images/caster_wheel.png" width="45%" alt="Caster wheel, all parts pulled apart">
<img src="images/pillow_block.png" width="45%" alt="Block with a ball bearing and two bolts">
<img src="images/bench_vise.png" width="45%" alt="Small bench vise with a sliding jaw">
<img src="images/quick_clamp.png" width="45%" alt="Quick-release clamp with a lever and a thumb nut">
<img src="images/servo_gripper.png" width="45%" alt="Gripper with two geared fingers around a servo">
<img src="images/linear_stage.png" width="45%" alt="Motorised linear stage with two rails and a screw">
</p>

## Quick start

You need Python 3.12 or newer, and [FreeCAD](https://www.freecad.org/) to open the parts. On Windows, in PowerShell:

```powershell
git clone https://github.com/christophersathya-bit/autonomous-cad-engineering.git
cd autonomous-cad-engineering
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest
```

The last command measures all parts and should end with `50 passed`.

* **build123d programs** run with the Python of this folder: `.venv\Scripts\python examples\cable_clip\cable_clip.py`
* **FreeCAD programs** run inside FreeCAD: *File > Open* the `.py` file, then press the green Run button

All sizes are in millimeters.

## Examples

| Part | Programs | What it shows | Runs in |
|---|---|---|---|
| [Spacer ring](examples/spacer_ring) | [wrong](examples/spacer_ring/spacer_ring_wrong.py), [checked](examples/spacer_ring/spacer_ring_checked.py) | A radius and diameter mix-up, and the check that finds it | FreeCAD |
| [Dome](examples/dome_mesh) | [one dome, four files](examples/dome_mesh/dome_meshes.py) | What an STL export loses, and what STEP keeps | FreeCAD |
| [Test cube](examples/test_cube) | [short](examples/test_cube/test_cube.py), [with tolerance](examples/test_cube/test_cube_with_tolerance.py) | Testing your setup, and why tests need a tolerance | build123d |
| [Cable clip](examples/cable_clip) | [three steps](examples/cable_clip/cable_clip.py) | Building a part in small steps that can each be checked | build123d |
| [Drawer knob](examples/drawer_knob) | [turned knob](examples/drawer_knob/drawer_knob.py) | From a flat outline to a solid: draw half, turn it once | build123d |
| [Door hinge](examples/door_hinge) | [one number changes all](examples/door_hinge/door_hinge.py) | Named sizes: change the height, and knuckles and screws follow | build123d |
| [Shelf bracket](examples/shelf_bracket) | [one rounded edge](examples/shelf_bracket/shelf_bracket.py) | Finding an edge by its position, not by its number | build123d |
| [Pipe flange](examples/pipe_flange) | [4, 6 or 8 holes](examples/pipe_flange/pipe_flange.py) | Describe one hole, let a pattern repeat it | build123d |
| [Pipe clamp](examples/pipe_clamp) | [brief and test](examples/pipe_clamp/pipe_clamp.py) | A short brief with numbers, and the test that checks each of them | build123d |
| [Hose adapter](examples/hose_adapter) | [adapter](examples/hose_adapter/hose_adapter_v1.py), [house rules](examples/hose_adapter/house_rules.md) | Rules in one file that an agent reads before every job | build123d |
| [Tool holder](examples/tool_holder) | [holder](examples/tool_holder/tool_holder.py) | The same part as a program and built live in FreeCAD over MCP | build123d |
| [Plant stand](examples/plant_stand) | [thick and thin legs](examples/plant_stand/plant_stand.py) | A bad change to try, compare and undo with Git | build123d |
| [Adapter plate](examples/adapter_plate) | [plate and inspection](examples/adapter_plate/adapter_plate.py) | Comparing a file with its brief: three hidden errors | build123d |
| [Belt pulley](examples/belt_pulley) | [pulley and bore test](examples/belt_pulley/belt_pulley.py) | A test on both sides of an edge, and an error that the volume does not show | build123d |
| [Oil manifold](examples/oil_manifold) | [blocked and repaired](examples/oil_manifold/oil_manifold.py) | Filling the empty space to prove that two holes are connected | build123d |
| [Shaft fits](examples/shaft_fits) | [turn, slide, press](examples/shaft_fits/shaft_fits.py) | Smallest and largest clearance of three standard fits | build123d |
| [Bearing cap](examples/bearing_cap) | [cap and comparison](examples/bearing_cap/bearing_cap.py) | Comparing the finished file with every size of a drawing | build123d |
| [Phone stand](examples/phone_stand) | [estimate and truth](examples/phone_stand/phone_stand.py) | Sizes from one picture with a coin: good near the coin, wrong far away | build123d |
| [Motor mount](examples/motor_mount) | [move four holes](examples/motor_mount/motor_mount.py) | Changing a STEP file without history, and proving that nothing else changed | build123d |
| [Worn knob](examples/worn_knob) | [clean part from a scan](examples/worn_knob/worn_knob.py) | Finding the original sizes in a rough scan, without copying the wear | build123d |
| [Desk lamp](examples/desk_lamp) | [three joints](examples/desk_lamp/desk_lamp.py) | One named angle per joint, and a mistake that only your eyes find | build123d |
| [Scissor lift](examples/scissor_lift) | [5 to 70 degrees](examples/scissor_lift/scissor_lift.py) | Checking the whole movement, and the force that a collision test does not know | build123d |
| [Pillow block](examples/pillow_block) | [bearing and bolts](examples/pillow_block/pillow_block.py) | Bought parts as simple shapes, and 120 pairs checked for overlap | build123d |
| [Caster wheel](examples/caster_wheel) | [exploded view and parts list](examples/caster_wheel/caster_wheel.py) | A wheel without overlaps that still cannot turn, and the tube that frees it | build123d |
| [Headphone hanger](examples/headphone_hanger) | [print without supports](examples/headphone_hanger/headphone_hanger.py) | Checking every triangle that faces down against the 45 degree rule | build123d |
| [Sheet tray](examples/sheet_tray) | [folded and flat](examples/sheet_tray/sheet_tray.py) | Bend allowance, K factor, and a DXF file with the bend lines on their own layer | build123d |
| [Steel beam](examples/steel_beam) | [by hand](examples/steel_beam/steel_beam.py), [stress check](examples/steel_beam/stresscheck.py) | A hand calculation, the same beam with finite elements, and a sharp corner | build123d, FreeCAD |
| [Valve body](examples/valve_body) | [model and drawing](examples/valve_body/valve_body.py), [drawing](examples/valve_body/valve_body_drawing.svg) | A workshop drawing made from the model, with datums and a position tolerance | build123d |
| [Quick clamp](examples/quick_clamp) | [plan](examples/quick_clamp/plan_first.md), [review](examples/quick_clamp/review.md), [corrected clamp](examples/quick_clamp/quick_clamp.py) | Planner, builder and critic: the first clamp passed its checks and could not hold anything | build123d |
| [Drone arm](examples/drone_arm) | [search](examples/drone_arm/lightest.py), [model](examples/drone_arm/drone_arm.py) | The lightest tube inside clear limits, and which limit decides | build123d |
| [Pipe saddles](examples/pipe_saddles) | [table](examples/pipe_saddles/saddles.csv), [program](examples/pipe_saddles/pipe_saddles.py) | Twenty parts from one table, and one row that must be refused | build123d |
| [Bench vise](examples/bench_vise) | [vise](examples/bench_vise/vise.py), [26 checks](examples/bench_vise/check_vise.py) | From a brief to a moving machine: every line of the brief is a test | build123d |
| [Servo gripper](examples/servo_gripper) | [gripper](examples/servo_gripper/gripper.py), [report](examples/servo_gripper/gripper_report.md) | Two geared fingers around a servo that you buy, and their force | build123d |
| [Linear stage](examples/linear_stage) | [stage](examples/linear_stage/stage.py), [checks](examples/linear_stage/analysis.py) | Real travel, bending of the rails and motor torque | build123d |

`spacer_ring_wrong.py`, `plate_with_errors.step`, `oil_manifold_blocked.step` and `quick_clamp_first.step` are wrong on purpose, and row 12 of `saddles.csv` too. Each folder also holds the parts as STEP and FreeCAD files, and STL where a mesh is useful.

## Measured results

| Part | Result |
|---|---|
| Ring, wrong and corrected | 40 mm and 20 mm wide: 4 times the material |
| Dome, 40 mm wide, as a mesh with 1, 0.1 and 0.01 mm deviation | 39.56, 39.95 and 39.995 mm wide |
| The same dome as a STEP file and as the finest mesh | 3 kB (exact) and 513 kB |
| Cube, 20 x 20 x 20 mm | prints 7999.999999999998: rounding, not a bug |
| Ring on a plate, only touching and 1 mm deep | 2 solids and 1 solid |
| Drawer knob, 25 mm high | 10691.40 mm³, the same as by hand |
| Door hinge, 60, 90 and 120 mm high | 3 solids each time, and no overlap between them |
| Shelf bracket: place of the inside edge in the list | number 9 without holes, number 24 with holes |
| Pipe flange with 4, 6 and 8 holes | 97226, 94945 and 92664 mm³, the same as by hand |
| Pipe clamp against its brief | 8 of 8 checks pass, 2 mm between the halves |
| Hose adapter, wall at both ends | 2.5 mm (the rule asks for at least 2.4) |
| Tool holder with a third hole of 12 and 18 mm | 61894.81 and 61046.58 mm³, the same in FreeCAD, build123d and by hand |
| Plant stand with 14 and 3 mm legs | 107316.81 and 72068.14 mm³; the thin legs have 1/474 of the bending stiffness |
| Plate with hidden errors | 7.5 instead of 8 thick; one hole 6.0 wide at x = 38.5 instead of 6.5 at x = 40 |
| Pulley with a bore of 10.5 instead of 10 | only 0.45 % less volume, but the bore test fails |
| Oil manifold, separate oil spaces | 2 in the blocked block, 1 in the repaired block |
| 10 mm shaft: turns, slides, pressed in | clearance 13 to 43, 0 to 24 and -32 to -8 micrometers |
| Phone stand, estimate and truth | 75 and 76 mm wide, but 121 and 101.5 mm high |
| Motor mount after moving four holes from 31 to 36 mm | the same volume, 0 mm³ difference outside the holes |
| Worn knob, scan against the clean part | 0.03 mm in the middle, 0.66 mm at the worn place |
| Desk lamp, last joint | 231.1 mm out and 151.7 mm high, the same as by hand |
| Scissor lift at 10, 40 and 70 degrees | 65.26, 149.70 and 203.14 mm high, never closer than 1 mm |
| Push for the scissor lift at 45, 10 and 5 degrees | 1, 5.7 and 11.4 times the load; at 0 degrees no force is enough |
| Caster wheel, air beside the wheel without and with the tube | 0 and 0.25 mm |
| Headphone hanger, 3734 triangles | none is flatter than 45 degrees above the first layer |
| Sheet tray, 120 x 80 x 25 mm inside, 1.5 mm thick | flat sheet 170.17 x 130.17 mm |
| Steel beam, by hand and in FreeCAD | 60 and 58.8 MPa, 0.76 mm both |
| Sharp steel angle with 8, 4, 2 and 1.5 mm elements | 24, 30, 35 and 43 MPa: it never settles |
| The same angle with a round corner, 8, 4 and 2 mm elements | 29, 28 and 29 MPa |
| Quick clamp, first version closed on a 25 mm tube | 0.2 mm of air all around: no force |
| Drone arm: 1784 allowed tubes | lightest 12.0 x 0.8 mm, 13.7 g; the bending decides, not the stress |
| Pipe saddles | 19 made and tested, 1 refused (wall 0.3 mm) |
| Bench vise | 26 of 26 checks, no collision from 0 to 50 mm |
| Servo gripper with 0.18 Nm | 1.6 N at each finger tip, 0 to 40 mm |
| Linear stage | 160.5 mm of travel (150 needed), rails bend at most 0.07 mm, motor needs 0.11 Nm |

## Working with an agent

1. Give the shape, size, position and units. Say "all sizes are in millimeters" first.
2. Change one thing at a time, and check it before the next change.
3. Ask for measurements, not only pictures.
4. Check that the number of solids is what you expect.
5. Ask for edges by position or direction, never by number: numbers change when the part changes.
6. Write the brief with numbers, and let a test check every number. A sentence in a report is not a measurement.
7. Keep your rules in one file that the agent reads before every job.
8. Commit before every big change, so that you can go back.
9. Let a second agent, in an empty chat, look for mistakes. The one that made the part should not approve it.
10. Ask what is not proven and what was left out.
11. Decide yourself what must be checked, and approve the final part yourself.

## What was tested, and what was not

* All programs ran with FreeCAD 1.1.3 and build123d 0.15.0 (Python 3.13) on Linux.
* On Windows, making the private environment and installing build123d worked. The tests have not been run on a Windows computer yet.
* No part has been printed or loaded yet. The grip of the cable clip and of the quick clamp, and the strength of the shelf bracket, are not proven, and the plant stand has no load test.
* The picture for the phone stand and the scan of the worn knob were made on a computer, so that the true sizes are known.
* The stress check runs inside FreeCAD and is not part of the tests.
* The desk lamp and the scissor lift show the motion only: pins and a real joint at the elbow are missing.
* The pipe flange is a study part and does not follow a flange standard.

## Licence

MIT: use the code and the CAD files freely, also in your own projects.
