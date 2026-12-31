# Linear stage - test report

Date: 2026-12-31  |  Model: `stage.py`  |  Checks: `analysis.py`

## 1. Collision check at the travel ends

All part pairs were intersected; any common volume > 0.001 mm^3 counts as a collision. Press and sliding fits (bearing in bore, rail in bearing) touch with zero volume and pass.

| Carriage position | Collisions | Gap to idler side | Gap to motor side |
|---|---|---|---|
| x = -75 mm | none | 7.00 mm | 153.50 mm |
| x = +75 mm | none | 157.00 mm | 3.50 mm |

Result: **PASS**

## 2. Real travel (hard stop to hard stop)

- Idler side: carriage -X face hits the idler block at x = -82.00 mm (7.00 mm beyond nominal).
- Motor side: nut flange hits the motor block at x = 78.50 mm (3.50 mm beyond nominal).
- **Real mechanical travel = 160.50 mm** (required 150 mm, margin 10.50 mm).
- Confirmed by re-checking: no overlap at the stops, overlap 0.5 mm beyond them: **PASS**.
- Set the software limits / end switches inside +/-75 mm; the 3.5 mm on the motor side is the tighter one.

## 3. Rail deflection, stage horizontal, 2 kg on the carriage

- Rail: D8 steel, E = 210 GPa, I = pi d^4/64 = 201.1 mm^4, free span L = 224 mm (between end-block faces).
- Moving weight: 2.00 kg load + 0.546 kg carriage, nut, bearings = 24.98 N, shared by 4 bearings -> P = 6.24 N per bearing, two bearings per rail 30 mm apart.
- Rail self-weight 3.87 N/m included. FE beam model, carriage swept over the full travel.

| Rail end condition | Max deflection | Carriage at | from load only (centre) | from self-weight |
|---|---|---|---|---|
| pinned (worst case) | **70.5 um** | x = +0.0 mm | 67.5 um | 3.0 um |
| clamped in sockets | **17.1 um** | x = +0.0 mm | 16.5 um | 0.6 um |

Hand check (pinned, two loads at centre): delta = P a (3L^2 - 4a^2) / (24 E I) = 67.5 um, matches the FE load-only value.
The real rail sits in 15 mm sockets with a grub screw, so it behaves between the two cases. Deflection is largest with the carriage in the middle and falls towards the ends. This counts the rails only; bearing play (LM8UU about 10-20 um) and base flatness add to it.

## 4. Motor torque, stage upright (screw vertical)

- Lifted weight: (2.00 + 0.546) kg x 9.81 = 24.98 N (rails carry no side load, so LM8UU friction is negligible).
- T = F x lead / (2 pi eta) = 24.98 N x 8 mm / (2 pi x 0.30) = **0.106 N m** (0.083 N m for the 2 kg alone).
- Steady lifting only: acceleration, the coupling and the 608 drag come on top. A typical 40 mm long NEMA 17 holds about 0.4 N m, but torque falls with speed. Choose the speed so the pull-out torque stays above about 2 x 0.11 = 0.21 N m.
- Back-driving: with eta = 0.30 the reverse efficiency (2 - 1/eta) = -1.33 < 0, so by this estimate the screw holds the load when the power is off. A lead-8 T8 screw is often back-drivable in practice (lower friction than assumed), so test it, or keep the motor energised / add a brake when the stage is upright.

## 5. Files

- `stage_end_min.step`: assembly, carriage at x = -75 mm (idler end)
- `stage_end_max.step`: assembly, carriage at x = +75 mm (motor end)
- `parts_list.csv`: parts list

## 6. Parts list

| # | Part | Description | Size | Qty | Material | Make/Buy | Unit mass g |
|---|---|---|---|---|---|---|---|
| 1 | base | Base plate 274 x 100 x 8 |  | 1 | Al 6061 | make | 609.3 |
| 2 | idler_block | Idler end block, 608 pocket |  | 1 | Al 6061 | make | 198.5 |
| 3 | motor_block | Motor end block, NEMA 17 face |  | 1 | Al 6061 | make | 372.3 |
| 4 | carriage | Carriage 60 x 90 x 38, flat top |  | 1 | Al 6061 | make | 438.1 |
| 5 | nut | T8 flanged nut, lead 8 |  | 1 | brass | buy | 12.9 |
| 6 | screw | Lead screw T8, lead 8 | D8 x 253.5 | 1 | steel | buy | 100.0 |
| 7 | bearing_608 | Ball bearing 608 (8 x 22 x 7) |  | 1 | steel | buy | 18.1 |
| 8 | coupling | Coupling 5 -> 8, D19 x 25 |  | 1 | Al 6061 | buy | 16.8 |
| 9 | motor | Stepper NEMA 17, 42.3 sq x 40 |  | 1 | steel | buy | 571.2 |
| 10 | rail | Linear rod 8 h6, hardened | D8 x 254 | 2 | steel | buy | 100.2 |
| 11 | lm8uu | Linear bearing LM8UU 8 x 15 x 24 |  | 4 | steel | buy | 23.8 |
| 12 | fastener | M3 x 12 socket head | motor to motor block | 4 | steel | buy |  |
| 13 | fastener | M3 x 10 socket head | nut flange to carriage | 4 | steel | buy |  |
| 14 | fastener | M3 x 6 grub screw | rail clamps | 4 | steel | buy |  |
| 15 | fastener | M5 x 16 socket head | end blocks to base | 4 | steel | buy |  |
| 16 | fastener | Shaft collar D8 | axial lock of screw at 608 | 2 | steel | buy |  |

Masses of bought parts come from the simplified model shapes (solid), so they are upper estimates.
