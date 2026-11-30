# E378 · Rebound from the ceiling before the first 4-2 gap

E366 and E370 start the upper gap with A released. E375 rules out the
late ordinary falls, and E373 rules out the plain east-bank return.
A fresh running jump from the west upper shelf can bump the Y80
ceiling, then approach the gap while already falling. This could
create a deep X480 contact before the ordinary earliest frame 6787.

R000 is the parent. An ordinary carry pass reaches X564.125 at raw
speed 40 with at least 132 integer camera pixels on 6843. A qualifying
movie must enter the intended 47/0 source pipe by 7160, keep that
destination during descent, enter the World 8 pipe by 7710 and
reach playable 8-1 by 7912. Check the original-start calibrated
displayed axe and ending to score a faster run.

## Starting movie and predicted sequence

Use the pinned E128 `upper-shelf-run.fm2`, SHA-256
`fa025e7518acd7217528d5b89d848c92e4a011c96124c54e623fd37b6cd3913d`,
and its local original-start `fceux-upper-shelf-001` trace. The earliest
branch is 6762 at X413.0625/Y112, camera X301, raw and cached 40,
force 172, right facing and movement. The primary sequence retains
the next Right+B update to reach X415.5625/Y112 at camera X303 with
force 144 on 6763. Verify the loaded Y80 brick and Y144 banks, the
original mask and cleared bounce timer before changing inputs.

Use Right+B+A on **6764–6771**, Left+B on **6783–6784**, and Right+B
on the unspecified rows through 6785. Source arithmetic predicts a
small-player head bump at X432/Y80 on 6771, with Mario at Y76. Check
the original brick's temporary `0x23` tile, active block slot,
original row and column, and the bounce writes that give vertical
speed zero. The resulting shallow rebound projects X467.875/Y114
on 6784, with both feet over air, followed by pre-correction
X470.3125/Y118 on 6785. A confirmed west correction should leave
X469.3125, raw zero, cache 39 and camera X358. The distinct primary
recovery uses Left+B on 6786 and B alone on 6787–6788. It projects
two eastward feet and X470.25/Y128 at the same camera on 6788,
two updates earlier than E344's strongest early Y128 support.
These are pretrial projections.

## Bounded controller and carry checks

1. Verify `PlayerHeadCollision`, `BumpBlock`, `JumpSwimSub`,
   `DoFootCheck`, `DoPlayerSideCheck` and `ImpedePlayerMove` in
   the verified source. Use the native harness from 6762 to compare
   fresh A on 6763–6765, held for 7–9 updates. Allow no brake, one
   Left+B on 6783 or 6784, or two Left+B on 6782–6783 or 6783–6784.
   Keep Right+B otherwise. Observe through 6790, including the exact
   primary recovery and the unchanged direct and restored controls.
   Allow at most 46 changed histories and 9,000 native advances.
   Preserve both controller ports outside these intended controller
   1 changes and keep all original commands.
2. Require the actual Y80 brick bump with its matching block slot,
   a live shallow fall inside X461–467.9375, and a real X480
   correction with the source destination intact. Stop a branch on
   a different ceiling or slot, an ordinary Y112 landing, or contact
   too late to improve the earlier carry. Check the primary contact
   and subsequent floor against the pretrial sequence. Confirm the
   exact geometry and timing before testing any continued route.
3. Keep at most four distinct observed useful contact or floor starts.
   Compare their exact ordinary shelf motion through 6843 with E363,
   allowing its normal grounded and airborne button choices and
   scoring actual camera and pace together. Verify the fixed controls
   and loaded tiles. Treat new mutable contacts that change the
   modeled terrain as separate evidence. Limit each carry to 12
   million model advances and 450,000 states per layer. A verified
   combined pass earns up to four native controller replays through
   6843 with at most 18,000 advances and one independent power-on
   FCEUX confirmation. Keep the strongest diagnostic from original
   start if the rebound changes the wall contact but the carry fails.
   Only a real 6843 pass earns the source-latch, World 8, 8-1 and
   calibrated displayed-axe timing checks.

Keep raw observations and unselected movies in `local/experiments/E378/`.

## Observed scout and primary carry follow-up

The scout confirms the X432/Y80 bump in all 46 changed histories.
The observed block state is `0x01` because `BlockObjectsCore` masks
the transient `0x11` state before the end-of-update observation.
The block slot, original row, original column and metatile agree
with the source, and the corrected check reuses the original native
trace. Twenty histories produce a live early X480 deep foot. The
primary reproduces X467.875/Y114 on 6784, X469.3125/Y118 at camera
X358 on 6785, both subsequent east corrections and the projected
X470.25/Y128 support on 6788.

Three alternative exact carries finish without a pass. The primary
reaches the 450,000-state limit during 6796 after 5,214,786 model
advances. Repeat only this primary with its remaining **6,785,214**
advance allowance and the same layer limit. Use the validated E363
movement and collision model unchanged. Replace only the broad
necessary pace and camera check with E375's favorable block bound
from the intermediate position, raw speed, current timer and
camera. Compare the two results separately.

The tighter check grants maximum ordinary acceleration with initial
force 255, cap 40 and support whenever favorable. A positive raw
speed supplies its current head start. A zero raw speed starts from
the full favorable remainder. A negative raw speed may start at
zero. Airborne coasting keeps raw speed and cannot exceed this
acceleration envelope. A normal ground skid zeros speed and force;
the bound lets the same motion block keep its more favorable speed
and phase. A later east correction gets a full pixel on its reset
update, even if the real incoming value is negative. A west
correction gets its favorable positive movement on that update
before the one-pixel shove. Both get a fresh hold and raw zero.
For the current timer, only the remaining held updates count before
ordinary scrolling. Retain a branch whenever the relaxed end can
still meet both the X and separation thresholds at raw cap.

Check the allowances against the pinned primary and recorded
E375 controls. Limit the arithmetic cache to 400,000 states and
its reset combinations to six million. If either arithmetic limit
is reached, retain the unchecked paths under the original E363
predicate. No new changed native histories are needed unless the
exact carry reaches the 6843 gate.

The independently pinned primary matches all 29 scout RAM rows
through 6790 from the original start. The refined primary carry
matches the E375 arithmetic control and completes 9,680 exact
advances. Its last layer is empty on 6792. The refinement uses
16,597 arithmetic states and 297,438 reset combinations, with no
fallback. The earlier Y128 support is verified local progress.

## Remaining observed contact states

The 20 qualifying native scout histories give 12 distinct contact
roots by frame, full modeled state and loaded terrain. Four roots
already received exact carry checks. Account for the remaining eight
held contact roots from the original scout files. Verify their movie
and trace receipts, classify the exact timing and held collision,
and compare the inherited updates from each candidate using E363's
ordered movement and loaded block buffer.

Reuse the primary follow-up's E375 arithmetic with one shared cache
and the same limits. Screen each full root for the combined 6843
pace and separation gate. An arithmetic rejection ends that root.
For surviving roots, use the unchanged E363 movement model and the
same necessary projection. Allow at most one million exact moves
per root, 12 million combined and 450,000 states in each layer.
Keep any arithmetic limit, exact layer cap, changed terrain or
missing observation attached to the affected root. No new controller
search or replay earns a timing claim without an actual joint pass.

## Result

All eight remaining roots pass the arithmetic screen. Their exact
comparisons complete **47,720** moves in total, with no width limit,
advance limit, unsupported terrain or fallback. Each loses the
joint pace and camera condition. The three alternative roots from
the original comparison also finish their supported model layers,
with paths that reach unsupported terrain counted outside their
scope. Those three record 25,408, 40,192 and 26,416 such moves.
The refined primary and eight later comparisons encounter zero
unsupported moves. The result accounts for the **12 distinct
observed scout contacts** within the stated model scope.

The [pinned ceiling rebound](candidates/ceiling-rebound.fm2) reaches
the Y128 floor on 6788, two updates earlier than E344's strongest
early floor. None of the tested carries supplies the earlier source
approach. No World 8 or full-run timing was measured.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
mkdir -p local/experiments/E378
for stage in scout carry pin; do
  python3 -B experiments/E378-four-two-ceiling-rebound-gap/rebound.py "$stage" \
    > "local/experiments/E378/$stage.json"
done
python3 -B experiments/E378-four-two-ceiling-rebound-gap/refine.py \
  > local/experiments/E378/refined.json
python3 -B experiments/E378-four-two-ceiling-rebound-gap/remaining.py \
  > local/experiments/E378/remaining.json
python3 -B experiments/E378-four-two-ceiling-rebound-gap/rebound.py report \
  | diff -u experiments/E378-four-two-ceiling-rebound-gap/evidence.json -
```
