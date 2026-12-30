"""Test cube with a good check: close enough, not exactly equal."""
from build123d import *

SIDE = 20
cube = Box(SIDE, SIDE, SIDE)
expected = SIDE ** 3
print("volume  ", cube.volume)
print("expected", expected)
print("PASS" if abs(cube.volume - expected) < 0.001 else "FAIL")
export_step(cube, "test_cube.step")
