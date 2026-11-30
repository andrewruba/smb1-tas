# E595 · Start the ordinary roof turn at warp lock

R000 is the timing reference. E591 started the roof brake
on 7609 across every four-aligned force and tied the best
right-pipe support positions. At the measured 7660 support,
E587's best ordinary return is X815.5 on 7710. The pipe
mouth ends at X812.9375. The camera reaches X770 and warp
control becomes 6 on 7596. Check the 13 additional updates
from that exact lock to see whether a prior speed and X
change can preserve a more westward first support.

## Bounds

1. Authenticate the same E408 controller preparations and
   E587/E591 original-start transfer, including intended
   47/0 on 7161 and room control on 7236. Replay the 64
   preparations ending on 7596 in one native batch within
   17,000 advances. Require X882.0625, Y32, raw 40 and the
   X770 lock with the different forces. Verify the loaded
   roof's head, side and foot tiles over the relevant pace
   range as the lock completes. Keep E564 as an ordered
   7631-turn control.
2. Compare all ordinary non-A ground effects and all four
   independent airborne directions from those measured
   states. Compare dry run-off on 7630–7633, excluding a
   second roof landing and the separate east-wall turn.
   Require raw −24 and first Y128 support on 7658 at
   X941.3125 or farther west, on 7659 at X937.75 or farther
   west, on 7660 at X935.5625 or farther west, or on
   7661 at X933.0625 or farther west. Allow up to 900
   million represented ground moves, five million ground
   states, 24 million ordered air moves and 550,000 air
   states per cohort. Report any incomplete boundary. Keep
   only the current ground layer unless a winning path
   requires predecessor recovery.
3. One strictly improved physical support earns at most
   one changed original-start FCEUX replay. A stronger
   measured return can use E579's checked ordinary inputs
   and local retuning. A real frame-rule gain needs World 8
   by 7710 or equivalent earlier playable timing, then the
   calibrated displayed axe. Preserve both ports, commands
   and opposing directions. Keep full receipts under ignored
   local E595.

### Vary the lock update itself

The first arm ties all four E591 run-off results. Its
movie hashes match the same 64 phase preparations in
E591, which remain reachable by continuing Right+B to
7609. Compare one remaining input window at the lock
itself. From all actual 7595 states try every distinct
non-A ground effect on 7596 that can reach at least
integer X882. When effects agree on the exact X and
horizontal movement tuple, keep one controller recipe.
Confirm each distinct state in a native batch within
46,000 advances, checking X770, warp 6,
actual facing, force and speed at lock. Compare the
union of both reachable X positions and movement states
through the same four release dates and limits. A new
physical support earns the existing one-pin allowance.

## Turn from the running lock

All 64 cap force preparations match X882.0625/Y32 at
raw 40 with camera X770 and warp control 6 on 7596. They
use **14,876 native advances**. The geometry comparison
checks 627 X and frame pairs in the pace envelope. Before first
run-off the ordinary ground effects remain over the flat
roof with clear head and side probes.

| Run-off | First support | Best X | Force states at best X |
| ---: | ---: | ---: | ---: |
| 7630 | 7658 | 941.3125 | 48 |
| 7631 | 7659 | 937.75 | 56 |
| 7632 | 7660 | 935.5625 | 64 |
| 7633 | 7661 | — | 0 |

All four comparisons finish. The bitsets represent
**2,370,382,110 ground moves**. The descent model takes
**7,596,396** ordered air moves. The largest layers hold
2,917,582 ground states and 137,540 air states. The
ground release counts and air counts match E591 on all
four dates. Because the same native movie prefixes can
reproduce every E591 start, the equal release counts
also establish that the extra 13 grounded updates add
no viable release state at these position targets.

## Changing the lock input

The 832 predicted pad effects that reach integer X882
reduce to 244 distinct position and movement states. The
**35,036 native advances** confirm all 244 at the same
X770 camera lock. The states include left-facing raw 39
at X882 and left-facing raw 40 at X882.0625. Both
positions are within the ordinary full-speed bound.

The larger union completes **2,481,005,505 represented
ground moves** and the same **7,596,396 air moves**. It
includes each original running lock and reaches the same
release count on all four dates. The extra pose and force
combinations therefore produce the same release sets
and support positions. No position gain qualifies for an
original-start candidate or an earlier World 8 check.
E518 retains the verified 7711 entry.

[Running-lock evidence](evidence.json) ·
[Lock-input evidence](lock-evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E595-four-two-warp-lock-turn
python3 -B "$experiment/warp_lock.py" --play | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/lock_inputs.py" --play | diff -u "$experiment/lock-evidence.json" -
```
