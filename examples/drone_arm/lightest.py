"""Find the lightest round tube that keeps every limit (one end fixed, a force at the other end)."""
from math import pi


def tube(outside, wall, length=180, force=15, stiffness=69000, density=2.70):
    """(mass in g, stress in MPa, end movement in mm)"""
    inside = outside - 2 * wall
    second = pi / 64 * (outside ** 4 - inside ** 4)
    mass = pi / 4 * (outside ** 2 - inside ** 2) * length * density / 1000
    return mass, force * length * outside / 2 / second, force * length ** 3 / (3 * stiffness * second)


def search(stress=60, move=1.0, wall=0.8, outside=22, **load):
    """all tubes that keep the limits, the lightest one first: (mass, outside, wall, stress, movement)"""
    good = []
    for a in range(1, int(outside * 2) + 1):
        for b in range(round(wall * 10), 5 * a // 2 + 1):
            d, t = a / 2, b / 10
            if 2 * t >= d:
                continue
            m, s, e = tube(d, t, **load)
            if s <= stress and e <= move:
                good.append((round(m, 1), d, t, round(s, 1), round(e, 2)))
    return sorted(good)


if __name__ == "__main__":
    found = search()
    print(len(found), "tubes keep the limits")
    for row in found[:5]:
        print("mass %5.1f g   outside %4.1f   wall %.1f   stress %4.1f MPa   moves %.2f mm" % row)
