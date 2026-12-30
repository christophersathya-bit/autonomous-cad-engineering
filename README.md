# Autonomous CAD Engineering

CAD parts written as Python code, for work with AI agents. Every part is measured before anyone trusts it.

An agent can write CAD code in seconds, and the picture can look perfect while the size is wrong. These examples show how to catch that: give each part a goal with numbers, measure the result, and let a test say pass or fail.

<p>
<img src="images/cable_clip.png" width="45%" alt="Cable clip with two screw holes">
<img src="images/dome_coarse.png" width="45%" alt="Dome saved as a coarse triangle mesh">
<img src="images/door_hinge.png" width="45%" alt="Door hinge with two leaves and a pin">
<img src="images/pipe_flange.png" width="45%" alt="Pipe flange with six bolt holes">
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

The last command measures all parts and should end with `16 passed`.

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

`spacer_ring_wrong.py` is wrong on purpose. Each folder also holds the parts as STEP and FreeCAD files, and STL where a mesh is useful.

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

## Working with an agent

1. Give the shape, size, position and units. Say "all sizes are in millimeters" first.
2. Change one thing at a time, and check it before the next change.
3. Ask for measurements, not only pictures.
4. Check that the number of solids is what you expect.
5. Ask for edges by position or direction, never by number: numbers change when the part changes.
6. Decide yourself what must be checked, and approve the final part yourself.

## What was tested, and what was not

* All programs ran with FreeCAD 1.1.3 and build123d 0.15.0 (Python 3.13) on Linux.
* On Windows, making the private environment and installing build123d worked. The tests have not been run on a Windows computer yet.
* No part has been printed or loaded yet. The grip of the cable clip and the strength of the shelf bracket are not proven.
* The pipe flange is a study part and does not follow a flange standard.

## Licence

MIT: use the code and the CAD files freely, also in your own projects.
