"""An oil block with one inlet and two outlets, and a check that the oil arrives everywhere (build123d).
In the first version the channel is too short. All sizes are in millimeters.   Run:  python oil_manifold.py"""
from build123d import *

LENGTH, SIDE, CHANNEL, OUTLET = 120, 40, 10, 8
OUTLETS = [(-10, 20), (35, 15)]                         # place, depth where the outlet starts
SHORT, LONG = 22, 35                                    # end of the channel: blocked, and repaired


def make_block(channel_end=LONG):
    up = (Align.CENTER, Align.CENTER, Align.MIN)
    block = Box(LENGTH, SIDE, SIDE, align=up)
    block -= Pos(-LENGTH / 2, 0, SIDE / 2) * Rot(0, 90, 0) * Cylinder(CHANNEL / 2, channel_end + LENGTH / 2, align=up)
    for x, z in OUTLETS:
        block -= Pos(x, 0, z) * Cylinder(OUTLET / 2, SIDE - z, align=up)
    return block


def oil_spaces(block):
    """fill the empty space: one connected piece means that the oil arrives everywhere"""
    return (Box(LENGTH, SIDE, SIDE, align=(Align.CENTER, Align.CENTER, Align.MIN)) - block).solids()


if __name__ == "__main__":
    for name, end in (("blocked", SHORT), ("repaired", LONG)):
        block = make_block(end); export_step(block, f"oil_manifold_{name}.step")
        print(f"{name}: volume {block.volume:.2f}, separate oil spaces: {len(oil_spaces(block))}")
