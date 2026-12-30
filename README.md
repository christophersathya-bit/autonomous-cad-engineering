# Autonomous CAD Engineering

CAD parts written as Python code, for work with AI agents. Every part is measured before anyone trusts it.

An agent can write CAD code in seconds, and the picture can look perfect while the size is wrong. These examples show how to catch that: give each part a goal with numbers, measure the result, and let a test say pass or fail.

<p>
<img src="images/cable_clip.png" width="45%" alt="Cable clip with two screw holes">
<img src="images/dome_coarse.png" width="45%" alt="Dome saved as a coarse triangle mesh">
<img src="images/door_hinge.png" width="45%" alt="Door hinge with two leaves and a pin">
<img src="images/pipe_flange.png" width="45%" alt="Pipe flange with six bolt holes">
<img src="images/pipe_clamp.png" width="45%" alt="Pipe clamp made of two equal halves">
<img src="images/tool_holder.png" width="45%" alt="Wall holder for four screwdrivers">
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

The last command measures all parts and should end with `27 passed`.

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

`spacer_ring_wrong.py`, `plate_with_errors.step` and `oil_manifold_blocked.step` are wrong on purpose. Each folder also holds the parts as STEP and FreeCAD files, and STL where a mesh is useful.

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

## Working with an agent

1. Give the shape, size, position and units. Say "all sizes are in millimeters" first.
2. Change one thing at a time, and check it before the next change.
3. Ask for measurements, not only pictures.
4. Check that the number of solids is what you expect.
5. Ask for edges by position or direction, never by number: numbers change when the part changes.
6. Write the brief with numbers, and let a test check every number. A sentence in a report is not a measurement.
7. Keep your rules in one file that the agent reads before every job.
8. Commit before every big change, so that you can go back.
9. Decide yourself what must be checked, and approve the final part yourself.

## What was tested, and what was not

* All programs ran with FreeCAD 1.1.3 and build123d 0.15.0 (Python 3.13) on Linux.
* On Windows, making the private environment and installing build123d worked. The tests have not been run on a Windows computer yet.
* No part has been printed or loaded yet. The grip of the cable clip and the strength of the shelf bracket are not proven, and the plant stand has no load test.
* The pipe flange is a study part and does not follow a flange standard.

## Licence

MIT: use the code and the CAD files freely, also in your own projects.
