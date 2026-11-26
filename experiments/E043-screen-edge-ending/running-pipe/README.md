# E043 — Running approach to the offset-building pipe

This four-entry prerequisite pilot asks whether R000 can reach the donor's
lower pipe foothold from a running approach and produce useful camera
separation. It does not claim that the complete ending setup is affordable.
The unchanged donor's four contact/recovery windows cost about106.9 ideal
running frames, while its useful high flag interaction leaves only about55
setup frames before the earlier ending interval (with clock differences still
to account for). A cheaper contact or exit must be measured before continuation.

## Parent and exact bounds

The parent is the complete R000 reference movie, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
Branch4797 is X2038.0625/Y176, grounded, raw/cache40, force52,
facing1/moving1 and RunningTimer6. The original next launch is4798.
The changed paths edit only P1 L/R/B/A at4798–4900 and restore the full original
suffix at4901. Preserve every other button, controller2, command, header and
all bytes through4797. In particular, simultaneous directions elsewhere are
retained exactly. No reset occurs in the evaluated window.

Exactly four complete histories: unchanged noop and launch4807/4808/4809.
Each changed path with launch `j` has this fixed schedule:

| Frames | P1 L/R/B/A |
| --- | --- |
| 4798 through j−2 | Right+B |
| j−1 | Left+B |
| j through j+10 | Right+B+A |
| j+11 through j+16 | Right+B |
| j+17 | Left+B |
| j+18 through j+32 | B only |
| j+33 through4900 | Right+B |

Only those four bits are replaced; other bits retain their original values.
B is explicitly added, rather than assumed to be inherited: holding only
Right on the delayed grounded approach would exhaust RunningTimer at4803
and cap the speed at24. The Left preparation loses1/16px, sets facing2, and
allows doubled air friction to restore40 on the launch frame. The fixed
post-contact Left changes moving direction; neutral directions then preserve
the source's +1px correction path. No input adapts to a failed prediction.

## Source calculation and measured geometry

The actual R000 block buffer has continuous floorY208 below the approach,
and a two-column pipeX2112–2143 with topY144 and bodyY160/176/192.
The donor first lands inside this pipe at6561, X2111.5/Y128, raw0/cache2,
force240, facing3/moving2. It then uses repeated +1px corrections before
jumping from rest. This is observed donor geometry, not donor/native agreement:
the authoritative donor evidence here is original-start FCEUX.

For cached speed>=28, source jump initialization is −5/upForce40/downForce144.
An11-frame A hold fromY176 reaches first nonrisingY118 on step17. The foot
sample is thereforeY150, low nibble6, within the pipe top and outside the
normal landing allowance0–4. `ChkFootMTile` calls `ImpedePlayerMove` with
the moving direction; the first rightward contact resets speed and subtracts1px.
An immediate Left input on the next frame can change moving direction to2;
subsequent invalid-foot corrections then add1px while falling.

The predicted launch4808 sequence, contingent on no earlier collision, is:

| Frame | Predicted decisive state |
| --- | --- |
| 4807 | Grounded Left+B preparation; raw39, facing2 |
| 4808 | Fresh running jump, raw40 restored |
| 4824 | Pre-contactX2105.5/Y118, raw/cache40, force176; foot correction leavesX2104.5/raw0 |
| 4825 | Left+B gives raw−2 before correction, thenX2105.375/raw0/cache2/force232/moving2 |
| 4831 | Pre-contactX2110.375/Y130; feet snapY128, left probeX+2 reaches2112, and +1 correction yieldsX2111.375 |
| 4832 onward | B-only grounded skid clears force while retaining moving2; left-side corrections can continue |

This is why the adjacent phase controls matter. Launch4807 is predicted to
reach the first lower landing about2.5px too far left: its right-side collision
would push back. Launch4809 is predicted to encounter the side earlier in its
ascent. These are source predictions; retain actual failures and decisive RAM.
The first nonrising state is computed after gravity, matching collision order.

Actual R000 has a raised plant atX2120/Y120 in this interval. Its horizontal
box can overlap when playerX reaches2110; the predicted path has fallen to
Y>=127 by then, below its raised box. Changed proximity, descent phase and all
enemy interactions still need the measured full RAM; this is not a safety proof.

Relevant source: `prg.asm`4357–4420 (input filtering, update and collision order),
4735–4802 (ground/air facing),4886–5088 (jump/caps/skid),5092–5148 (friction),
6540–6550 and6664–6719 (vertical arithmetic),11180–11275 (feet/sides),
11547–11589 (correction), and9717 onward (plant motion).

## Measurements and controls

Use the unchanged bounded input harness through4900. There is no synthetic
RAM success target and no next-level timing claim. Every entry reaches the
fixed horizon. The local observer is the established E042 geometry observer,
changed only to collect full RAM at4798–4900. Its inherited full-savestate
restore and unchanged repeated-baseline checks remain intact.

The wrapper reconstructs the exact completed job and checks its movie, ROM,
config, harness, runner and job bytes. The original branch and103 baseline
snapshots must match the prior complete R000 observation; all103 noop snapshots
must match baseline. All five terminal RAMs (baseline plus four entries) must
match the harness. The515 full snapshots preserve plant slots and terrain as
well as player/camera state. The original donor's native startup mismatch is
unrelated to this reset-containing R000 parent and is not silently repaired here.

Score same-history paired X, camera, separation, speed/cache, height and ground
state at each contact and at4841/4860/4900, alongside the exact same-frame R000
state. Confirm whether a rightward foot reset is followed by moving2 corrections,
the first Y128 ground frame, plant survival and the first subsequent grounded
running state. A larger separation alone does not demonstrate a route gain.
Retain any distinct useful contact prefix even if the fixed recovery fails;
any new recovery family requires a separate definition and root authorization.
No continuation or wider search is automatic.

## Execution only after review, commit and GO

```sh
python3 experiments/E043-screen-edge-ending/running-pipe/check_definition.py
python3 scripts/try_inputs.py --config experiments/E043-screen-edge-ending/running-pipe/config.json --out local/experiments/E043/running-pipe-001 --timeout 180
python3 experiments/E043-screen-edge-ending/running-pipe/observe.py --run local/experiments/E043/running-pipe-001 --out local/experiments/E043/running-pipe-observed-001
```

The check reconstructs all four full movie hashes and never starts an emulator.
No gameplay has been run for this definition. All input movie exports remain
local until the actual measured state justifies retaining a representative.
