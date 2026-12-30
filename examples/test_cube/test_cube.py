from build123d import *
cube = Box(20, 20, 20)
print(cube.volume)
export_step(cube, "test_cube.step")
