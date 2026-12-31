# Critic review: `clamp.step` against `plan.md`

- Reviewer: critic (did not build the part; `clamp.step` and `clamp.py` are unchanged).
- Date: 2026-12-30
- Method: my own measurements on the **exported STEP files**, re-imported with build123d 0.15.0 from `../../.venv`. I did not use the builder's numbers.
- Scripts: `critic/measure.py`, `critic/extra.py`, `critic/extra2.py`, `critic/tierod_check.py`. Scratch round-trip files are in `critic/tmp/`.
- Note: `test_clamp.py` (section 7 of the plan) **does not exist**. No tester run backs any of the plan's T1–T14. Everything below comes from my own checks.

## Verdict

**Not accepted.** The geometry matches the plan's dimensions very closely. But:

1. one exported solid is **invalid**;
2. the design as planned and modelled **applies no clamping force**;
3. several of the plan's own tests are **wrong or cannot pass** as written.

---

## A. Defects in the delivered part

### A1. Tie rod is an invalid solid in every exported STEP (fails T1 on re-import, T14 intent) — **major**
- In `clamp.step`, `out/clamp_closed.step` and `out/clamp_open.step`, re-importing gives 6 solids, but `tie_rod.is_valid == False`. The other five are valid.
- The broken face is the eye's outer cylinder (R3.5, centre (25, 13.735)). `Shape.fix()` does not repair it.
- In memory, `make_tie_rod()` is valid. The STEP round-trip is what breaks it: exporting the tie rod alone and re-importing it also gives an invalid solid.
- Root cause (confirmed by experiment): the shank Ø`ROD_D` = 4.0 equals the eye thickness `EYE_T` = 4.0. The shank cylinder is exactly **tangent** to both eye end faces (z = ±2), which leaves degenerate tangent seams on the eye cylinder.
  - With a Ø3.9 shank, the same rod round-trips as valid.
- This is a plan-level parameter clash that the builder carried through. Fix it in the plan (e.g. `EYE_T` 4.0 → 4.2 with `SLOT_W` 4.6, or a Ø3.9 neck at the eye), not by hiding it in the code.
- The builder's own print-out (`valid=True`) is measured in memory, so it does not prove the exported file is good.

### A2. No other part defects found
See section D for what matched.

---

## B. Design problems (in the plan, reproduced faithfully by the model)

### B1. The clamp produces **zero clamping force** — **critical, not proven to work at all**
- The plan (section 2) models the closed state as "cam just touches ear A, ear gap still at its free value of 1.5". What I measured in the closed STEP:
  - lever–half A distance = 0.000 (touching, zero overlap);
  - ear gap = 1.500;
  - a Ø25.0 tube overlaps neither half (0.000 mm³);
  - even a Ø25.38 probe overlaps neither half, so a maximum-size Ø25.2 tube is also loose.
- The tie rod length is fixed: head at y = −9.75, pivot at y = 13.735, with no thread or adjuster ("threads out of scope").
- So the whole 1.97 cam stroke is spent closing the 1.97 air gap between the cam and ear A. Closing the lever squeezes nothing.
- The plan's own section 6 numbers show the shortfall. Gripping a 25.0 tube needs about 0.4/0.68 × 1.5 ≈ **0.86 mm** of ear closure (≈ 0.43 mm for Ø25.2, ≈ 1.3 mm for Ø24.8). The design provides **0 mm**.
- The statement "stroke 1.97 > ear gap 1.5" does not prove clamping. Stroke only matters if it acts on the ears, and here it does not.
- Needed: a preload budget. The pivot-to-head length must be shorter than the free stack (ears + gap) by the required closure plus margin, or there must be an adjustable nut. Then re-check the closed state as an interference fit that is taken up elastically.

### B2. Over-centre latch is smaller than manufacturing tolerance — **major, not proven**
- Over-centre rise d_peak − d_closed = 7.000 − 6.985 = **0.015 mm** (I measured the same cam d(θ) from the STEP geometry).
- That is below the plan's own ±0.05 dimensional tolerance (section 7) and far below FDM/PETG accuracy (±0.1–0.2).
- A ±0.05 error in pivot height either removes the latch or turns it into a 0.06+ mm press. The latch cannot be guaranteed by this geometry.
- Also, without preload (B1) there is no force to hold the lever over-centre at all.

### B3. Closed lever is not held at 160°; it rotates until it lands on the ring at ≈164.3° — **minor / clarify**
- Past 160° the cam lifts off: distance 0.0016 at 160.5°, 0.0145 at 164°.
- The handle's underside hits the outer surface of half A at **θ ≈ 164.27°**, near (4.7, 16.8). At that angle d = 6.969.
- So any latching torque carries the lever about 4.3° further until the handle rests on the ring. The ring is the real stop, even though the plan says a stop pad is "out of scope".
- The "lever-to-ring clearance closed ≥ 1.0 (1.46)" requirement therefore only holds in a state the lever will not stay in.
- The plan should either accept the ring as the stop (and check hand pressure on PETG there) or add the stop pad.

### B4. The hinge cannot open with the tie rod fitted; the `hinge_open` state is not reachable — **major for "quick-release" intent**
- Ear holes are closed holes, and the head is captured under ear B.
- With the lever open, the rod can drop only 1.97 (the cam gap). Rotating half B about (−22, 0):
  - **−1°: no overlap;**
  - **−2°: 0.10 mm³;**
  - **−2.4°: 2.1 mm³;**
  - **−3°: 18.8 mm³ overlap with the rod.**
- The hinge opens about 2°, not 15°.
- With the rod in its closed position, B overlaps the rod by 14–106 mm³ anywhere from −0.5° to −10°. The rod only clears at −12° and beyond.
- So T12 (end state only, rod left out) passes for a state that cannot be reached. The ring has to slide on axially, and the hinge does nothing for fitting.
- If side-loading onto the tube is intended, ear B needs an open slot, or the rod must swing out.

### B5. Cam bears right on the edge of the ear-A rod hole — **minor, risk**
- Closed contact line: x = 25.174, cheeks at |z| ∈ [2.2, 5.2]. The Ø4.4 hole edge at x = 25.174 is at |z| = 2.193.
- Measured lever-to-hole-wall distance: **0.0014 mm**.
- The cam load is applied right at the hole edge in printed PETG, which risks edge crushing and creep. Neither the plan nor the model addresses this.

### B6. Pins have no axial retention — **minor**
Both pins are plain Ø3.0 in Ø3.3 holes, with no head, press fit or clip. Nothing in the plan stops them sliding out.

### B7. Not checked by anyone
- Hand force ≤ 60 N: the plan says "not tested in CAD", and with B1 it is meaningless anyway.
- Knuckle wall (4 − 1.65 = 2.35 mm PETG): no limit is given.
- Strength of a "print for demo" Ø4 tie rod.

---

## C. Errors in the plan's tests (section 7). A test suite written to the plan would be wrong.

### C1. T3 bounding box is wrong — **will fail on a correct part**
- Plan: y ∈ [−9.75, 34.2]. Measured: **y ∈ [−17.500, 34.191]**. The ring of half B reaches y = −17.5, so −9.75 (tie-rod head) is not the minimum.
- Plan says "both limits come from the handle tip". Measured x_max = **31.174** comes from the **cam cheek** (centre 25.174 + R6), not the handle.
- x_min = −26.834 and y_max = 34.191 do come from the handle tip, as stated.

### C2. T6 "min distance A–B with x < 0 ≥ 0.35" cannot pass
- Measured **0.200**. That is the planned `KNUCKLE_GAP` 0.2 between A's knuckles and B's knuckle/web, and it is correct by the plan's own parameters.
- The ring split alone (−14 < x < 0) measures 0.400.
- The test must exclude the knuckle zone or use 0.2 as its limit.

### C3. T11 over-centre exception window is wrong and the 10° step hides it
- The cam overlaps half A for θ in (140°, 160°), symmetric about the 150° peak, not only in 150°–160°.
- Measured (2° steps, depth ≤ 0.015, so physically fine):

  | θ | Overlap with A (mm³) |
  |---|---|
  | 142° | 0.011 |
  | 146° | 0.040 |
  | 150° | 0.052 |
  | 154° | 0.040 |
  | 158° | 0.011 |

- Many of these are above the 0.01 mm³ limit. A 10° sweep samples only 160, 150 and 140, so it never sees 142–148.
- The test should state the exception as "depth ≤ 0.02 for 140°–160°" and use finer steps.
- "Maximum of d between 140° and 160°" and "d(160) < d(150)" follow from the formula and say nothing about the CAD.

### C4. T12 only checks the end angle
It cannot catch the path collision in B4. Even with the rod left out, a swept check is needed if the hinge is meant to open.

### C5. Section 6 "Ear gap … tube is gripped before the ears bottom out"
This is true geometrically, but it assumes the cam drives the ears, which B1 shows it does not.

---

## D. What I measured that matches the plan

| Item | Plan | Measured (from STEP) |
|---|---|---|
| Solids in closed STEP | 6 | 6, with labels half_a … pivot_pin present |
| Validity | all valid | 5 valid, **tie_rod invalid** (A1) |
| Volumes (mm³) | bands in T2 | A 3949.3, B 3777.7, lever 3139.9, rod 485.8, hinge pin 84.823, pivot pin 73.513: all in band |
| Bore | Ø25.4 ± 0.05 | R12.700 face. Ø25.38 probe: 0 overlap; Ø25.42 probe: overlaps. Ø25.0: 0.000; Ø25.8: 94.2 mm³ on each half |
| Ring OD | 35 | R17.500 |
| Ear gap | 1.5 ± 0.05 | 1.5000 (x ∈ [15, 31] and all x > 0) |
| Ear hole | Ø4.4 at x = 25, z = 0, both ears | R2.2 axis (25, ·, 0) along Y on both halves: coaxial |
| Ring split gap | 0.4 | 0.400 |
| Knuckles | A z ∈ [−6, −2.2], [2.2, 6]; B [−2, 2]; Ø8 at (−22, 0) | exact; axial gaps 0.200 |
| Pin clearances | 0.15 radial | 0.150 (hinge pin to A and B, pivot pin to rod and lever) |
| Pivot | (25, 13.735) | eye hole axis (25.000, 13.7348) |
| Cam | R6 offset 1.0 at −80° when closed | cheek centre (25.174, 12.750), R6.0, z ∈ ±[2.2, 5.2] |
| Handle tip | arc centre 52.5 from pivot | R2.5 at (−24.334, 31.691) → 52.50 from pivot |
| Closed interference | all pairs < 0.01 | all pairs 0.00000 |
| Cam / head contact | 0.00–0.02 | 0.000 / 0.000 |
| Lever-to-ring clearance, closed | ≥ 1.0 (1.46) | 1.457 |
| Open state | no interference; lever–A ≥ 1.5; cam gap ≥ 1.8 | no overlap; 1.9696; 1.9696 |
| Cam d(θ) | 6 + cos(θ − 150) | measured from geometry: 6.9848 / 7.0000 / 5.0152 at 160 / 150 / −20 |
| Sweep vs B, tie rod, pivot pin | no overlap | 0 at every 2° step |
| Ear fillets | R1 outer ear edges | 4 × R1 on the x = 31 end face of each ear, applied (not silently skipped) |
| STL files | one per part | all 6 present, non-empty |
| `out/clamp_closed.step` vs `clamp.step` | same | same 6 volumes |

## E. Required before acceptance

1. Fix the tangency (A1) in plan and model. Re-export, and show that every re-imported solid is valid.
2. Redesign for preload (B1), with a stated ear-closure target per tube tolerance. Re-derive the over-centre margin so it is larger than the print tolerance (B2).
3. Decide on the lever stop (B3) and the hinge/side-load intent (B4).
4. Correct T3, T6, T11 and T12 in the plan (C1–C4). Then **write and run `test_clamp.py`**. Until then none of T1–T14 is proven by the team.
