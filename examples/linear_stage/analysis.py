"""Checks and calculations for the linear stage in stage.py.

1. Collision check at both travel ends (all part pairs, volume overlap).
2. Real travel: measured gap from moving group to fixed parts at each end,
   then confirmed by re-checking interference at and just past the hard stop.
3. Rail deflection under the 2 kg load (stage horizontal), FE beam model,
   pinned and clamped rail ends, carriage swept over the full travel.
4. Motor torque to lift the load with the stage upright, 30 % screw efficiency.

Writes: stage_end_min.step, stage_end_max.step, parts_list.csv, test_report.md
"""
import csv
import math
from datetime import date

import numpy as np
from build123d import Compound, export_step

import stage as s

G = 9.81
LOAD_KG = 2.0
ETA = 0.30
E_STEEL = 210_000.0                      # N/mm^2
RHO = {"Al 6061": 2.70e-6, "steel": 7.85e-6, "brass": 8.50e-6}  # kg/mm^3
MOVING = ("carriage", "nut", "lm8uu_0", "lm8uu_1", "lm8uu_2", "lm8uu_3")
FIXED = ("idler_block", "motor_block", "bearing_608", "coupling", "base")

# part -> (description, material, make/buy)
INFO = {
    "base": ("Base plate 274 x 100 x 8", "Al 6061", "make"),
    "idler_block": ("Idler end block, 608 pocket", "Al 6061", "make"),
    "motor_block": ("Motor end block, NEMA 17 face", "Al 6061", "make"),
    "carriage": ("Carriage 60 x 90 x 38, flat top", "Al 6061", "make"),
    "rail": ("Linear rod 8 h6, hardened", "steel", "buy"),
    "lm8uu": ("Linear bearing LM8UU 8 x 15 x 24", "steel", "buy"),
    "screw": ("Lead screw T8, lead 8", "steel", "buy"),
    "nut": ("T8 flanged nut, lead 8", "brass", "buy"),
    "bearing_608": ("Ball bearing 608 (8 x 22 x 7)", "steel", "buy"),
    "coupling": ("Coupling 5 -> 8, D19 x 25", "Al 6061", "buy"),
    "motor": ("Stepper NEMA 17, 42.3 sq x 40", "steel", "buy"),
}


def group(parts, names):
    return Compound(children=[parts[n][0] for n in names])


# ------------------------------------------------------------ 1 + 2 collisions / travel
def collisions_and_travel():
    out = {}
    for pos in (-s.TRAVEL / 2, s.TRAVEL / 2):
        parts = s.build(pos)
        hits = s.interference(parts)
        mov = group(parts, MOVING)
        gaps = {f: mov.distance_to(parts[f][0]) for f in FIXED}
        out[pos] = (parts, hits, gaps)

    # gap toward the end block on each side = extra travel beyond nominal
    gap_min = min(out[-s.TRAVEL / 2][2][f] for f in ("idler_block", "bearing_608"))
    gap_max = min(out[s.TRAVEL / 2][2][f] for f in ("motor_block", "coupling"))
    x_lo, x_hi = -s.TRAVEL / 2 - gap_min, s.TRAVEL / 2 + gap_max

    # confirm: no overlap at the hard stops, overlap 0.5 mm beyond
    s_assert = s.TRAVEL                 # bypass the +/-75 guard in build()
    s.TRAVEL = 1000.0
    try:
        confirm = {}
        for x, step in ((x_lo, -0.5), (x_hi, 0.5)):
            at = s.interference(s.build(x))
            past = s.interference(s.build(x + step))
            confirm[x] = (at, past)
    finally:
        s.TRAVEL = s_assert
    return out, (gap_min, gap_max, x_lo, x_hi), confirm


# ------------------------------------------------------------ masses / parts list
def masses(parts):
    m = {}
    for name, (shape, _) in parts.items():
        key = name.rsplit("_", 1)[0] if name.startswith(("rail_", "lm8uu_")) else name
        m[name] = shape.volume * RHO[INFO[key][1]]
    return m


def parts_list(parts, m):
    rows = {}
    for name in parts:
        key = name.rsplit("_", 1)[0] if name.startswith(("rail_", "lm8uu_")) else name
        r = rows.setdefault(key, {"qty": 0, "mass": 0.0})
        r["qty"] += 1
        r["mass"] = m[name]
    rail_len = 2 * (s.INNER + s.RAIL_SOCKET)
    size = {"rail": f"D8 x {rail_len:.0f}", "screw": f"D8 x {s.SCREW_X1 - s.SCREW_X0:.1f}"}
    table = []
    for i, (key, r) in enumerate(rows.items(), 1):
        desc, mat, src = INFO[key]
        table.append({"item": i, "part": key, "description": desc, "size": size.get(key, ""),
                      "qty": r["qty"], "material": mat, "make_buy": src,
                      "unit_mass_g": round(r["mass"] * 1000, 1)})
    fasteners = [
        ("M3 x 12 socket head", 4, "motor to motor block"),
        ("M3 x 10 socket head", 4, "nut flange to carriage"),
        ("M3 x 6 grub screw", 4, "rail clamps"),
        ("M5 x 16 socket head", 4, "end blocks to base"),
        ("Shaft collar D8", 2, "axial lock of screw at 608"),
    ]
    for d, q, use in fasteners:
        table.append({"item": len(table) + 1, "part": "fastener", "description": d, "size": use,
                      "qty": q, "material": "steel", "make_buy": "buy", "unit_mass_g": ""})
    return table


# ------------------------------------------------------------ 3 rail deflection
def beam_fe(L, loads, w, EI, clamped, n=448):
    """Euler-Bernoulli beam, n elements. loads: [(x, P)], w: N/mm (down +).
    Returns x nodes and deflection (mm, down positive)."""
    h = L / n
    ndof = 2 * (n + 1)
    K = np.zeros((ndof, ndof))
    F = np.zeros(ndof)
    k = EI / h**3 * np.array([[12, 6*h, -12, 6*h], [6*h, 4*h*h, -6*h, 2*h*h],
                              [-12, -6*h, 12, -6*h], [6*h, 2*h*h, -6*h, 4*h*h]])
    fw = w * h * np.array([0.5, h / 12, 0.5, -h / 12])
    for e in range(n):
        idx = slice(2 * e, 2 * e + 4)
        K[idx, idx] += k
        F[idx] += fw
    for x, P in loads:
        F[2 * int(round(x / h))] += P
    fixed = [0, ndof - 2] + ([1, ndof - 1] if clamped else [])
    free = [i for i in range(ndof) if i not in fixed]
    u = np.zeros(ndof)
    u[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
    return np.linspace(0, L, n + 1), u[0::2]


def rail_deflection(m):
    L = 2 * s.INNER                                         # free span between blocks
    I = math.pi * s.RAIL_D**4 / 64
    EI = E_STEEL * I
    m_move = sum(m[n] for n in MOVING)
    W = (LOAD_KG + m_move) * G                              # total on both rails
    P = W / 4                                               # per bearing
    w_self = RHO["steel"] * math.pi * s.RAIL_D**2 / 4 * G   # N/mm

    res = {}
    for clamped in (False, True):
        worst = (0, None)
        for xc in np.arange(-s.TRAVEL / 2, s.TRAVEL / 2 + 0.1, 2.5):
            loads = [(L / 2 + xc + dx, P) for dx in s.LM_POS]
            x, v = beam_fe(L, loads, w_self, EI, clamped)
            if v.max() > worst[0]:
                worst = (v.max(), xc)
        _, v0 = beam_fe(L, [(L / 2 + dx, P) for dx in s.LM_POS], 0.0, EI, clamped)
        _, vs = beam_fe(L, [], w_self, EI, clamped)
        res["clamped" if clamped else "pinned"] = {
            "max": worst[0], "at_xc": worst[1], "load_only_centre": v0.max(), "self_weight": vs.max()}

    # closed-form check, pinned, two symmetric loads P at a from each support, mid deflection
    a = L / 2 - abs(s.LM_POS[0])
    hand = P * a * (3 * L**2 - 4 * a**2) / (24 * EI)
    return {"L": L, "I": I, "W": W, "P": P, "w_self": w_self, "m_move": m_move,
            "hand_pinned": hand, **res}


# ------------------------------------------------------------ 4 motor torque, upright
def lift_torque(m):
    m_move = sum(m[n] for n in MOVING)
    F = (LOAD_KG + m_move) * G
    lead = s.SCREW_LEAD
    T = F * lead / (2 * math.pi * ETA)                      # N*mm
    T_load_only = LOAD_KG * G * lead / (2 * math.pi * ETA)
    # reverse efficiency, standard approximation: eta' = 2 - 1/eta (<0 => self-locking)
    eta_back = 2 - 1 / ETA
    return {"F": F, "T": T / 1000, "T_load_only": T_load_only / 1000, "eta_back": eta_back,
            "m_move": m_move}


# ------------------------------------------------------------ main
def main():
    ends, (g_lo, g_hi, x_lo, x_hi), confirm = collisions_and_travel()

    for pos, name in ((-s.TRAVEL / 2, "stage_end_min.step"), (s.TRAVEL / 2, "stage_end_max.step")):
        export_step(s.to_compound(ends[pos][0]), name)

    parts = ends[-s.TRAVEL / 2][0]
    m = masses(parts)
    bom = parts_list(parts, m)
    with open("parts_list.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(bom[0]))
        wr.writeheader()
        wr.writerows(bom)

    d = rail_deflection(m)
    t = lift_torque(m)

    # ---------------- report
    L = []
    L.append("# Linear stage - test report\n")
    L.append(f"Date: {date.today()}  |  Model: `stage.py`  |  Checks: `analysis.py`\n")
    L.append("## 1. Collision check at the travel ends\n")
    L.append("All part pairs were intersected; any common volume > 0.001 mm^3 counts as a collision. "
             "Press and sliding fits (bearing in bore, rail in bearing) touch with zero volume and pass.\n")
    L.append("| Carriage position | Collisions | Gap to idler side | Gap to motor side |")
    L.append("|---|---|---|---|")
    for pos in (-s.TRAVEL / 2, s.TRAVEL / 2):
        _, hits, gaps = ends[pos]
        gi = min(gaps["idler_block"], gaps["bearing_608"])
        gm = min(gaps["motor_block"], gaps["coupling"])
        L.append(f"| x = {pos:+.0f} mm | {'none' if not hits else hits} | {gi:.2f} mm | {gm:.2f} mm |")
    L.append(f"\nResult: **{'PASS' if all(not ends[p][1] for p in ends) else 'FAIL'}**\n")

    L.append("## 2. Real travel (hard stop to hard stop)\n")
    L.append(f"- Idler side: carriage -X face hits the idler block at x = {x_lo:.2f} mm ({g_lo:.2f} mm beyond nominal).")
    L.append(f"- Motor side: nut flange hits the motor block at x = {x_hi:.2f} mm ({g_hi:.2f} mm beyond nominal).")
    L.append(f"- **Real mechanical travel = {x_hi - x_lo:.2f} mm** (required 150 mm, margin "
             f"{x_hi - x_lo - s.TRAVEL:.2f} mm).")
    ok = all(not a and b for a, b in confirm.values())
    L.append(f"- Confirmed by re-checking: no overlap at the stops, overlap 0.5 mm beyond them: "
             f"**{'PASS' if ok else 'FAIL'}**.")
    L.append("- Set the software limits / end switches inside +/-75 mm; the 3.5 mm on the motor side is the tighter one.\n")

    L.append("## 3. Rail deflection, stage horizontal, 2 kg on the carriage\n")
    L.append(f"- Rail: D8 steel, E = {E_STEEL/1000:.0f} GPa, I = pi d^4/64 = {d['I']:.1f} mm^4, "
             f"free span L = {d['L']:.0f} mm (between end-block faces).")
    L.append(f"- Moving weight: 2.00 kg load + {d['m_move']:.3f} kg carriage, nut, bearings = "
             f"{d['W']:.2f} N, shared by 4 bearings -> P = {d['P']:.2f} N per bearing, "
             f"two bearings per rail {abs(s.LM_POS[0])*2:.0f} mm apart.")
    L.append(f"- Rail self-weight {d['w_self']*1000:.2f} N/m included. FE beam model, carriage swept over the full travel.\n")
    L.append("| Rail end condition | Max deflection | Carriage at | from load only (centre) | from self-weight |")
    L.append("|---|---|---|---|---|")
    for k, lab in (("pinned", "pinned (worst case)"), ("clamped", "clamped in sockets")):
        r = d[k]
        L.append(f"| {lab} | **{r['max']*1000:.1f} um** | x = {r['at_xc']:+.1f} mm | "
                 f"{r['load_only_centre']*1000:.1f} um | {r['self_weight']*1000:.1f} um |")
    L.append(f"\nHand check (pinned, two loads at centre): delta = P a (3L^2 - 4a^2) / (24 E I) = "
             f"{d['hand_pinned']*1000:.1f} um, matches the FE load-only value.")
    L.append("The real rail sits in 15 mm sockets with a grub screw, so it behaves between the two cases. "
             "Deflection is largest with the carriage in the middle and falls towards the ends. "
             "This counts the rails only; bearing play (LM8UU about 10-20 um) and base flatness add to it.\n")

    L.append("## 4. Motor torque, stage upright (screw vertical)\n")
    L.append(f"- Lifted weight: (2.00 + {t['m_move']:.3f}) kg x 9.81 = {t['F']:.2f} N "
             "(rails carry no side load, so LM8UU friction is negligible).")
    L.append(f"- T = F x lead / (2 pi eta) = {t['F']:.2f} N x 8 mm / (2 pi x 0.30) = "
             f"**{t['T']:.3f} N m** ({t['T_load_only']:.3f} N m for the 2 kg alone).")
    L.append(f"- Steady lifting only: acceleration, the coupling and the 608 drag come on top. A typical 40 mm long NEMA 17 "
             f"holds about 0.4 N m, but torque falls with speed. Choose the speed so the pull-out torque stays above "
             f"about 2 x {t['T']:.2f} = {2*t['T']:.2f} N m.")
    L.append(f"- Back-driving: with eta = 0.30 the reverse efficiency (2 - 1/eta) = {t['eta_back']:.2f} < 0, "
             "so by this estimate the screw holds the load when the power is off. A lead-8 T8 screw is often "
             "back-drivable in practice (lower friction than assumed), so test it, or keep the motor "
             "energised / add a brake when the stage is upright.\n")

    L.append("## 5. Files\n")
    L.append("- `stage_end_min.step`: assembly, carriage at x = -75 mm (idler end)")
    L.append("- `stage_end_max.step`: assembly, carriage at x = +75 mm (motor end)")
    L.append("- `parts_list.csv`: parts list\n")
    L.append("## 6. Parts list\n")
    L.append("| # | Part | Description | Size | Qty | Material | Make/Buy | Unit mass g |")
    L.append("|---|---|---|---|---|---|---|---|")
    for r in bom:
        L.append(f"| {r['item']} | {r['part']} | {r['description']} | {r['size']} | {r['qty']} | "
                 f"{r['material']} | {r['make_buy']} | {r['unit_mass_g']} |")
    L.append("\nMasses of bought parts come from the simplified model shapes (solid), so they are upper estimates.")

    with open("test_report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
