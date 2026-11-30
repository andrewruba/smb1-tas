# E587 · Compare all cap forces at the 4-2 roof turn

R000 is the timing reference. E518 enters World 8 on
7711 and E579's later return lands far enough west to
come within one sixteenth of the pipe on 7711 while
running. E583 adds four measured starts on 7615 and
finds no better position. E408 already derives every
four-aligned horizontal force at its original-start
7546 Y32 support. Carry those controller states forward
at full speed and check all actual forces on 7615. The
goal is a farther-west first right-pipe support on
7659 or 7660, then actual earlier World 8 entry.

## Bounds

1. Authenticate the E408 original-start 248-pattern
   roof and E400 parent, the E408 controller paths and
   the E564/E579 timing controls. Keep the source and
   first room history of the E408 family. From the roof
   on 7546 hold Right+B through 7615 at raw 40. Inherit
   E564's turn from 7616 onward in the control. Pin one
   unchanged-phase transfer from original start through
   support. Play up to 64 controller preparations from
   the actual 7484 start in a native batch within 17,000
   advances. Require the exact 7615 position X929.5625,
   camera X770, warp control 6 and the same dry movement
   state with every measured force kept separately.
2. Start from the union of measured X and force pairs.
   Use E579's ordinary ground and ordered fall physics,
   exact position bitsets, all stock non-A ground effects
   and all four airborne directions. Compare first dry
   east run-offs on 7631 and 7632, excluding a new roof
   landing and the separately bounded eastern wall.
   Require raw −24 at Y128 and X937.75 or farther west
   on 7659, or X935.5625 or farther west on 7660. Allow up
   to 350 million represented ground moves, three million
   ground states, 24 million air moves and 550,000 air
   states per cohort. Report any incomplete boundary.
3. A new westward sixteenth earns at most one recovered
   controller path and one original-start replay through
   its first support. If it offers a closer projected
   return, test E579's ordinary return and verify the best
   matching physical route through playable 8-1. Correct
   World 8 by 7710 requires earlier playable 8-1 and the
   calibrated displayed axe. Preserve both ports, original
   commands and opposing directions. Keep bulk work under
   ignored local E587.

### Check the return from all tied support phases

The 7660 comparison ties E579's X935.5625 at raw −24
in all 64 horizontal force phases. Use E486's complete
ground, fresh-jump and air movement effects for the ten
updates through 7670. Grant any mix of those effects,
even when the required height or support is absent.
Apply its favorable acceleration and running cap for the
rest of the return. Keep the exact force and movement
tuple at each early step and record each force's best
X on 7710. Also apply E486's first-correction allowance
after 7670 as a separate comparison. Allow up to two
million distinct movement states and twelve million
transitions. Replay one actual earlier-path force only
if its position can beat E579 after the order and terrain
checks. Verify any qualifying 7711 or 7710 entry in FCEUX.

## Results

The original-start transfer enters 47/0 on 7161, starts
the warp room on 7236 and reaches X929.5625 on 7615 at
raw 40, phase 228. Its inherited turn misses the usual
7659 footing. On 7660 it stands at X944.75 at raw −17.
All 64 controller preparations in the native batch still
reach that same 7615 cap position with the intended
different horizontal force bytes. The comparison takes
**16,130 native advances**. The measured force-12 branch
reproduces E564's 7659 control position and motion in the
ordered model.

| Run-off frame | First support | Represented ground moves | Ordered air moves | Best X | Force states at best X |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 7631 | 7659 | 66,232,515 | 1,697,716 | 937.75 | 56 |
| 7632 | 7660 | 86,544,525 | 1,484,840 | 935.5625 | 64 |

Both comparisons finish. No phase gains a sixteenth
against the measured supports. All 7660 ties have the
same cached speed, facing, movement and running state
and cover every four-aligned horizontal force.

The return calculation completes **5,052,960** exact
early effects in 236,453 states. The geometry check
covers all relaxed early positions through 7670 with
unobstructed head and side probes. The best ordinary
7710 X is **815.5**, matching the existing E579 replay.
Forces 0, 4, 8, 12, 16 and 20 share that bound. With a
first position correction after 7670, the favorable
X is 816.5. The pipe mouth ends at X812.9375. This
support would need an earlier or more westward arrival
before the current return can challenge 7710. No new
ordered return or original-start candidate qualifies.

[Roof evidence](evidence.json) · [Return pace evidence](pace-evidence.json) ·
[Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E587-four-two-all-cap-roof-turn-forces
python3 -B "$experiment/cap_forces.py" --play | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/return_pace.py" | diff -u "$experiment/pace-evidence.json" -
```
