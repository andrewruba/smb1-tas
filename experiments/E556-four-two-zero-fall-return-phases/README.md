# E556 · Tune the return from the westward zero-fraction support

Use R000 for timing and E162's actual zero-fraction clear
drop. E553 confirms its Y127 pose on 7659 and actual
right-pipe support on 7660 at **X936.25/Y128, raw −24**.
Its favorable X814.75 on 7710 is stronger than E538's
X817.1875, while still short of the earlier mouth. The prior
active return from E518's different 7659 support enters
World 8 on 7711. E532, E539 and E554 screen different,
already verified support dates. E548's route returns later.

This fall stays capped from 7653. Releasing Left in its
final seven updates can preserve actual foot position while
changing the stored friction fraction. The best input effect
can be smaller than a pixel and still survive the return.

## Bounds

- Authenticate the pinned E162 clear-drop inputs and full
  RAM trace, the intended 7161 source, X770 camera, active
  warp control 6 and the E025 loaded terrain. Match every
  ordinary capped fall update from 7653–7660. Compare
  clearing Left on the last zero through seven updates.
  Verify that each change preserves the complete movement
  pose except for the stored horizontal force.
- Use the eight real input-derived phases at the same
  f7660 support. Follow E554's stock ordered movement.
  Compare effective grounded non-Down prep and first jumps
  through 7672. Use independent first-air horizontal input
  effects through 7671, then Left+B. Use first holds of
  1–32 and one possible fresh middle-pipe jump after 1–8
  supported updates with 1–5 A, or walk off. Try dedicated
  Down and Down+Left where accepted on 7710–7713. Exclude
  side resets and depth past Y192. Record a favorable
  pace bound and both the 7710 position and actual
  World 8 entry. Allow two million modeled moves and
  120,000 states per layer per phase, with no cutoff hidden.
- Replay up to two distinct qualifying controller paths
  through 7713 within 8,000 native advances and compare
  each with its restored control. Prefer the strongest
  phase and the original force 128 with the same return
  inputs when both enter. If the shared continuation
  fails from force 128, compare its best ordered result.
  Pin genuine small gains and verify playable 8-1 through
  7940 from original start. Only actual World 8 by 7710,
  playable 8-1 on 7912 and a calibrated earlier axe can
  establish a frame-rule gain. Preserve both ports,
  commands and opposite direction masks. Store bulk
  output under ignored E556.

### Complete the near-entry comparison

The first pass reaches its width or move limit before the
mouth for all eight phases. Keep that incomplete receipt.
Shorten the sought latch window to **7710–7712** and apply
the same position/speed bound to the earlier deadline.
Keep the original launch, hold and both-pipe input choices.
Allow 2,500,000 moves and 150,000 states per layer per phase
in this second comparison. Report the earlier window only.

## Results

The pinned E162 movie confirms the seven capped fall
updates from 7653 to the actual 7660 support. The
ordered model derives all eight 32-aligned force phases
from one set of reachable coast counts. The first pass
through 7713 hits its planned width or move limit in
each phase. The tighter 7710–7712 comparison completes
all eight phases in **5,431,583** ordered moves, with a
maximum of 36,606 retained states per update. Each
phase yields a correct 7712 entry. Neither route
type yields Down on 7710 or 7711.

The [retained movie](candidates/zero-fall-return.fm2)
clears Left on 7657–7660. Mario still lands on the
right pipe at X936.25/Y128 and raw −24. The retained
horizontal force is 0 in place of 128. The two native
tapes give both phases identical return inputs,
including fresh A on 7663 and A2 on 7690. The
force-0 tape reaches the middle pipe on 7683.

| Verified checkpoint | Original force 128 | Four coasts, force 0 |
| --- | ---: | ---: |
| X on 7710 | 816.5 | 816.1875 |
| World 8 X on 7712 | 811.5 | 811.1875 |
| Playable 8-1 | 7933 | 7933 |

The gain is **5/16 pixel** under the matched inputs.
The native pair and restored control take 7,893 updates.
Both original-start FCEUX replays match all 61 native
samples and confirm playable 8-1. The first startup of
the selected movie times out before collecting RAM.
The retry completes in the pinned emulator.

E518 still reaches X815.1875 on 7710 and latches on
7711. The best 4-2 timing and the earlier frame rule
remain unchanged.

[Compact evidence](evidence.json)

```sh
set -o pipefail
experiment=experiments/E556-four-two-zero-fall-return-phases
mkdir -p local/experiments/E556
python3 -B "$experiment/return_phases.py" --initial > local/experiments/E556/report.json
python3 -B "$experiment/return_phases.py" --play | diff -u "$experiment/evidence.json" -
```
