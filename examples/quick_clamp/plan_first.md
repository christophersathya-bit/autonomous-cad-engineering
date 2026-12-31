# Plan: Quick-Release Clamp for a Ø25 Tube

Planner's document. **Nothing is built in this step.** The builder writes the CAD code, and the tester writes and runs the checks, both from this plan.

- Units: **millimetres** and degrees.
- CAD: **build123d**.
- Python: `../../.venv/Scripts/python` (from this folder).
- Deliverables (made later by the builder or tester):
  - `clamp.py`: builds all parts and the assembly. It exports STEP and STL to `out/`.
  - `test_clamp.py`: pytest checks from section 7.
  - `out/clamp_closed.step`, `out/clamp_open.step`, and one `out/<part>.stl` per part.

---

## 1. Concept

A ring in two halves (**A** upper, **B** lower) goes around the tube.

- On the **−X side** the halves are joined by a 3-knuckle hinge with a steel pin.
- On the **+X side** each half has an **ear**. A **tie rod** passes through both ears:
  - its **head** sits under ear B;
  - its **eye** at the top carries a **cam lever** on a pivot pin.
- When the lever is swung closed, the eccentric cam pushes down on ear A. This closes the ear gap and squeezes the tube.
- The lever goes 10° over-centre, so it stays shut by itself.

Parts (6):

| # | Part | Material (intent) | Qty |
|---|------|-------------------|-----|
| 1 | `half_a` (upper ring half) | PETG / PA12 print | 1 |
| 2 | `half_b` (lower ring half) | PETG / PA12 print | 1 |
| 3 | `hinge_pin` | steel dowel Ø3 | 1 |
| 4 | `tie_rod` (head + shank + eye) | steel / print for demo | 1 |
| 5 | `lever` (cam + handle) | PETG / PA12 print | 1 |
| 6 | `pivot_pin` | steel dowel Ø3 | 1 |

## 2. Coordinate system

- Tube axis = **Z**. The ring centre is at the origin.
- The ring spans **z ∈ [−6, 6]**, so its width is 12.
- Split plane = XZ (y = 0). Half A is at y > 0 and half B at y < 0.
- The hinge is at −X and the clamp ears are at +X.
- The lever turns about an axis parallel to Z and lies in the XY plane.
- Angles are measured in XY from +X, counter-clockwise (CCW) positive.
- The assembly is modelled in the **closed, unloaded** state: the cam just touches ear A and the ear gap is still at its free value of 1.5.

## 3. Key parameters (put all of them at the top of `clamp.py`)

| Name | Value | Note |
|------|-------|------|
| `TUBE_D` | 25.0 | nominal tube OD (tolerance ±0.2) |
| `BORE_D` | 25.4 | ring bore; 0.2 radial slip clearance |
| `RING_OD` | 35.0 | wall 4.8 |
| `RING_W` | 12.0 | axial width, z ∈ [−6, 6] |
| `SPLIT_GAP` | 0.4 | gap between the halves at the hinge side (\|y\| < 0.2) |
| `EAR_GAP` | 1.5 | free gap between the ears (\|y\| < 0.75 for x > 0) |
| `EAR_X` | [13, 31] | ear extent in X |
| `EAR_T` | 6.0 | ear thickness in Y. A: y ∈ [0.75, 6.75]; B: y ∈ [−6.75, −0.75] |
| `ROD_X` | 25.0 | X of the tie rod axis (rod axis is parallel to Y, at z = 0) |
| `EAR_HOLE_D` | 4.4 | clearance hole for the Ø4 rod, through both ears along Y |
| `HINGE_X` | −22.0 | hinge axis at (−22, 0), parallel to Z |
| `KNUCKLE_OD` | 8.0 | |
| `PIN_D` | 3.0 | hinge pin and pivot pin |
| `PIN_HOLE_D` | 3.3 | all pin holes, in both the knuckles and the lever/eye |
| `KNUCKLE_GAP` | 0.2 | axial gap between the knuckles |
| `ROD_D` | 4.0 | tie rod shank |
| `HEAD_D`, `HEAD_T` | 8.0, 3.0 | head at y ∈ [−9.75, −6.75] |
| `EYE_OD`, `EYE_T` | 7.0, 4.0 | eye is centred on the pivot, z ∈ [−2, 2] |
| `CAM_R` | 6.0 | radius of each cam cheek disc |
| `CAM_E` | 1.0 | eccentricity (pivot to disc centre) |
| `OVERCENTRE` | 10° | |
| `PIVOT` | (25.0, 13.735) | = ear top 6.75 + `CAM_R` + `CAM_E`·cos10° |
| `LEVER_CLOSED` | 160° | handle direction when closed (pointing −X, 20° up) |
| `LEVER_OPEN` | −20° | closed angle −180° (handle rotated clockwise (CW)) |
| `CHEEK_T` | 3.0 | two cheeks: z ∈ [−5.2, −2.2] and [2.2, 5.2] |
| `SLOT_W` | 4.4 | slot between the cheeks (fits the 4.0 eye) |
| `HANDLE_L` | 55.0 | from the pivot to the handle tip along the lever axis |
| `HANDLE_T` | 5.0 | handle thickness in XY, perpendicular to the lever axis |
| `HANDLE_W` | 10.4 | handle width in Z (= 2·`CHEEK_T` + `SLOT_W`) |

## 4. Part geometry

### 4.1 Half A (upper)
1. Start with the annulus: Ø35 OD, Ø25.4 ID, z ∈ [−6, 6].
2. Keep only **y ≥ 0.2**, then also remove the region **x > 0 and y < 0.75**. This gives the 1.5 ear gap on the clamp side.
3. **Ear:** add a box x ∈ [13, 31], y ∈ [0.75, 6.75], z ∈ [−6, 6].
   - Subtract the bore cylinder again, so the ear does not go into the bore.
   - Cut a Ø4.4 hole along Y at (x = 25, z = 0).
4. **Hinge knuckles:** two knuckles, each Ø8 and coaxial with the hinge axis.
   - Ranges: z ∈ [−6, −2.2] and z ∈ [2.2, 6].
   - Each knuckle has a web, box x ∈ [−22, −15], y ∈ [0.2, 4], over the same z range.
   - Subtract the bore again.
   - Drill a Ø3.3 hole along the hinge axis.
5. Fillet: outer ear edges R1. Knuckles: no fillets. A fillet here is optional and must not break the tests.

### 4.2 Half B (lower)
1. This is the mirror of A in y, with these changes:
   - **One** middle knuckle at z ∈ [−2, 2], with web x ∈ [−22, −15], y ∈ [−4, −0.2].
   - Ear at y ∈ [−6.75, −0.75].
2. The knuckle has the same Ø3.3 hole.

The hinge axis at x = −22 with knuckle radius 4 leaves **0.5** radial clearance to the other half's Ø35 outer surface (x = −17.5). So the halves never overlap as they turn.

### 4.3 Hinge pin
- Cylinder Ø3.0 × 12, on the axis (−22, 0), z ∈ [−6, 6].

### 4.4 Tie rod
1. **Head:** Ø8 × 3, on the axis x = 25, z = 0, y ∈ [−9.75, −6.75].
2. **Shank:** Ø4, y ∈ [−6.75, 13.735].
3. **Eye:**
   - Cylinder Ø7, axis parallel to Z, centred on the pivot (25, 13.735), z ∈ [−2, 2].
   - Ø3.3 cross hole on the same axis.
4. Fuse all three into one solid.

### 4.5 Lever
Build it in a local frame, then rotate it about the pivot to the needed angle θ.

Local frame: pivot at the origin, handle along +x′.

1. **Cam cheeks:**
   - Two discs R6, each `CHEEK_T` = 3 thick, at z ∈ [−5.2, −2.2] and [2.2, 5.2].
   - Disc centre = pivot + 1.0·(cos(θ − 240°), sin(θ − 240°)) in world coordinates. In local coordinates this is an offset of 1.0 at angle **−240° (= 120°)** from the handle axis.
   - When closed (θ = 160°), the lobe points at −80°. That is 10° past straight down (−90°), on the far side of the opening direction, so the lever is over-centre.
2. **Handle:**
   - Box from x′ = 7.5 to x′ = 55, thickness 5 in y′ (centred), width 10.4 in Z.
   - Round the tip with R2.5 in the XY plane.
   - Join it to the cheeks with a bridge box from x′ = 3.5 to 7.5, the same section as the handle, **with the slot**. The slot is cut by step 3.
3. **Slot:** remove z ∈ [−2.2, 2.2] everywhere within radius 7.5 of the pivot. This gives the eye and shank room to pass through the full 180° swing.
4. **Pivot hole:** Ø3.3 along Z through both cheeks, at the pivot.
5. The lever is one solid: both cheeks are joined through the handle bridge.

### 4.6 Pivot pin
- Cylinder Ø3.0 × 10.4, on the pivot axis, z ∈ [−5.2, 5.2].

## 5. Assembly states

| State | Lever θ | Half B | Notes |
|-------|---------|--------|-------|
| `closed` | 160° | as modelled | the default; this goes into the export |
| `open` | −20° | as modelled | lever swung 180° CW |
| `hinge_open` | −20° | B rotated −15° about the hinge axis (opening) | the tie rod and lever may be left out of this state; only the ring is checked |

The cam contact distance (from the pivot to the lowest point of the cam, straight down) is d(θ) = 6 + 1.0·cos(θ − 240° + 90°).
- closed: d = **6.985**
- peak: d = 7.000 at θ = 150°
- open: d = **5.015**

So the stroke is 1.97, which is more than `EAR_GAP` of 1.5.

## 6. Design limits and checks

| Item | Limit | Reason |
|------|-------|--------|
| Bore Ø | 25.4 ± 0.05 | slip fit on a 25.0 ± 0.2 tube |
| Ear gap (free) | 1.5 ± 0.05 | hinge geometry: closing it takes about 0.68 diametral bore reduction, which is more than the 0.4 clearance, so the tube is gripped before the ears bottom out |
| Cam stroke d_closed − d_open | ≥ 1.8 | must be larger than the ear gap, plus margin |
| Over-centre rise d_peak − d_closed | 0.01 – 0.05 | positive, so the lever latches without a large snap force |
| Minimum ring wall | ≥ 4.5 | (35 − 25.4)/2 = 4.8 |
| Wall around the ear hole (hole edge to ear edge) | ≥ 3.5 | 31 − 25 − 2.2 = 3.8 |
| Lever-to-ring clearance, closed | ≥ 1.0 | calculated: 1.46 |
| Knuckle-to-other-half clearance | ≥ 0.4 | calculated: 0.5 |
| Pin hole clearance (radial) | 0.15 | 3.3 / 3.0 |
| Hand force, intent | ≤ 60 N at the tip | 55 mm handle; not tested in CAD |
| Interference between parts, any state | volume < 0.01 mm³ | |
| Every solid | `is_valid`, one solid | |

## 7. Tests (`test_clamp.py`, pytest)

Load the parts by importing builder functions from `clamp.py`: `build_parts(state)` returns a dict of name → `Part`. Unless stated otherwise, the tolerance on a dimension is ±0.05.

**T1 – Validity**
- Each of the 6 parts is valid and has exactly 1 solid.

**T2 – Volumes** (sanity bands, mm³)

| Part | Volume band |
|------|-------------|
| half_a | 3 500 – 4 800 |
| half_b | 3 300 – 4 600 |
| lever | 2 500 – 3 700 |
| tie_rod | 400 – 650 |
| hinge_pin | 84.8 ± 1 |
| pivot_pin | 73.5 ± 1 |

**T3 – Bounding box, closed assembly** (±0.5)
- x ∈ [−26.8, 31.2]
- y ∈ [−9.75, 34.2]
- Both limits come from the handle's R2.5 rounded tip, whose arc centre is 52.5 from the pivot.
- z ∈ [−6, 6]

**T4 – Bore**
1. A Ø25.0 × 14 cylinder (the tube) does not overlap either half: overlap volume < 0.01.
2. A Ø25.8 cylinder **does** overlap both halves: overlap volume > 1. This shows the bore is not oversized.

**T5 – Ear gap**
- Minimum distance between ear A and ear B, measured in the box x ∈ [15, 31] = 1.5.
- Hole axes are coaxial (x = 25, z = 0).

**T6 – Hinge split gap**
- Minimum distance between half A and half B, measured with x < 0, ≥ 0.35.
- Axial gap between neighbouring knuckles = 0.2.

**T7 – No interference, closed**
- All part pairs have overlap volume < 0.01.
- Pins in their holes count as non-interfering, because of the 0.15 clearance.

**T8 – Cam contact, closed**
- Distance from the lever to half A = 0.00 – 0.02 (they touch).
- Distance from the tie rod head to half B = 0.00 – 0.02.

**T9 – Lever clearance, closed**
- Distance from the lever to half A, measured with x < 20 (handle region), ≥ 1.0.

**T10 – Open state**
- No interference between any pair.
- Distance from the lever to half A ≥ 1.5. This includes the cam: it is lifted, and its gap is ≥ 1.8.

**T11 – Sweep**
- Rotate the lever from 160° to −20° in 10° steps.
- At each step the lever must not overlap half A, half B, the tie rod or the pivot pin, with the tie rod held at its closed position.
- **Exception:** an overlap of up to 0.02 in cam depth is allowed at 150°–160°. This is the over-centre peak, which in reality is taken up by elastic preload.
- Record d(θ) and assert:
  - its maximum is between 140° and 160°;
  - d(160°) < d(150°).

**T12 – Hinge opening**
- Rotate half B −15° about (−22, 0).
- No overlap with half A or the hinge pin.

**T13 – Over-centre numbers** (pure math, no CAD)
- stroke ≥ 1.8
- 0.01 ≤ d_peak − d_closed ≤ 0.05

**T14 – Export**
- The STEP and STL files exist in `out/` and are not empty.
- When the STEP is re-imported, the closed assembly has 6 solids.

## 8. Builder notes

- Make the parameters module-level constants, and derive `PIVOT` from them; do not hard-code it.
- Build B from its own operations, not from `mirror(A)`, because the knuckle layout differs.
- Do every boolean subtraction of the bore **after** adding the ears and webs.
- Place the lever with `Rot(Z=θ)` about the pivot, using `Pos(PIVOT) * Rot(...) * local_lever`.
- Keep the fillets small (≤ R1) and leave them off knuckles, cam faces and contact faces.
- Out of scope: threads, tube-wall compliance or FEA, and a lever stop pad. A stop pad is a possible next step if the over-centre latch proves weak.
