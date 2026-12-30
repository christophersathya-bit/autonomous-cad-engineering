# Autonomous CAD Engineering

CAD parts written as Python code, for work with AI agents. Every part is measured before anyone trusts it.

An agent can write CAD code in seconds, and the picture can look perfect while the size is wrong. These examples show how to catch that: give each part a goal with numbers, measure the result, and let a test say pass or fail.

<p>
<img src="images/cable_clip.png" width="45%" alt="Cable clip with two screw holes">
<img src="images/dome_coarse.png" width="45%" alt="Dome saved as a coarse triangle mesh">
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

The last command measures all parts and should end with `7 passed`.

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

`spacer_ring_wrong.py` is wrong on purpose. Each folder also holds the parts as STEP and FreeCAD files, and STL where a mesh is useful.

## Measured results

| Part | Result |
|---|---|
| Ring, wrong and corrected | 40 mm and 20 mm wide: 4 times the material |
| Dome, 40 mm wide, as a mesh with 1, 0.1 and 0.01 mm deviation | 39.56, 39.95 and 39.995 mm wide |
| The same dome as a STEP file and as the finest mesh | 3 kB (exact) and 513 kB |
| Cube, 20 x 20 x 20 mm | prints 7999.999999999998: rounding, not a bug |
| Ring on a plate, only touching and 1 mm deep | 2 solids and 1 solid |

## Working with an agent

1. Give the shape, size, position and units. Say "all sizes are in millimeters" first.
2. Change one thing at a time, and check it before the next change.
3. Ask for measurements, not only pictures.
4. Check that the number of solids is what you expect.
5. Decide yourself what must be checked, and approve the final part yourself.

## What was tested, and what was not

* All programs ran with FreeCAD 1.1.3 and build123d 0.15.0 (Python 3.13) on Linux.
* The Windows commands above have not been run on a Windows computer yet.
* The cable clip has not been printed yet, so its grip on a real cable is not proven.

## Licence

MIT: use the code and the CAD files freely, also in your own projects.
