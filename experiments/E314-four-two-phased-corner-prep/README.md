# E314 · Prepare all running phases for the first 4-2 brick corner

E311 matches the strongest measured 4-2 clip from R000's original start.
It reaches X563.5 with 132 integer pixels of camera separation on 6843,
the correct source pipe on 7161, and the World 8 pipe on 7711. The earlier
interval needs the World 8 pipe by 7710. The established source approach
screen is X564.125 with running pace and at least 132 pixels of separation
on 6843. Playable 8-1 and the calibrated displayed axe measure any saving.

E309 covers all two-update ground preparations and the fixed eleven-A
jump from one acceleration remainder on 6770. Its deepest first-foot
contact is X473.6875 at camera X361, a sixteenth short of its continuation
gate. E204 observes all 64 remainder values one update later on the wider
E122 prefix, but uses only the inherited last preparation. E237 changes
the remainder from the remake without combining every grounded preparation.
Test all 64 controller-reachable starting remainders with the E309 controls.
[E204 phases](../E204-four-two-preclip-force/README.md) · [E237 remake phases](../E237-four-two-remake-clip-phases/README.md) · [E309 corner](../E309-four-two-fast-corner-gate/README.md)

## Exact running starts

Start after 6632 of the tracked [E311 remake transfer](../E311-four-two-native-remake-start/candidates/remake-from-r000.fm2),
SHA-256 `192f82846d338f925eaf93a8cb81086429cdc2ed407f4140b370aa3c35be9b79`.
The E311 native control matches the pinned FCEUX run through the section.
At 6770 the transfer is grounded at X433.0625/Y176, raw/cache 40,
remainder 220, facing and moving right, camera X321 and running timer 10.
The E309 phase-three control has the same movement and camera state
with remainder 4. E204's archived 6771 snapshots likewise share that
frame's movement and camera shape across all 64 residues. Observe the
actual 6770 states on E311 so that each first preparation has a verified
starting state.

Reuse E237's capped airborne omissions. The saved E311 movement matches
all four windows. Removing Right on an update in 6633–6644 preserves
position and speed and adds 56 modulo 256 to the inherited remainder.
Omitting Right in the ordered list 6664–6682, 6687–6705, 6715–6727 adds
28 modulo 256 per update. For each integer `n` from 0 through 63, omit
Right on the first `e = max(0, (n - 50) // 2)` updates of the earlier
window and the first `n - 2*e` updates of the ordered later list. Preserve
A, B, all other buttons, controller 2, and every original FM2 command.
The projected 6770 remainders are `(220 + 28*n) % 256`.

Replay the 63 changed histories and the direct and restored controls
through 6770. The ceiling is 15,602 native advances. Compare full RAM
on the unchanged control with the saved E311 FCEUX trace. On each
changed path verify the expected remainder accumulation during the
omissions and the real position, speed, facing, vertical state, timers,
camera, side bits, and loaded collision tiles at the end. Feed the
comparison only the observed usable starts and report missing residues.

## Fixed corner comparison

At 6771 and 6772 choose all combinations of Left, Right and B
independently, for at most 4,096 two-update schedules. Keep simultaneous
Left+Right intact. Use the game movement calculation and verify both
updates against all 64 archived native E309 preparations. Keep grounded
Y176 poses with positive speed, cache at least 25, clear side bits, no
carried platform scroll and the expected room terrain. A fresh 6773
jump from each such pose must use the running vertical profile.

Hold B throughout 6773–6789. Hold fresh A on 6773–6783 and choose all
four horizontal masks independently on every update. Use E309's
checked motion, verified brick metatiles and small-Mario probe order.
Require positive motion, camera no farther east than X361, and the
same vertical path to the first descending foot check on 6789. A
left-side mask may clear Left without moving Mario. Retain one actual
controller prefix per identical movement and camera state on each
update. Cap the screen at 500,000 states in a layer and 16 million
movement advances. If a ceiling is reached, report the completed
updates and covered residues. Check that the admitted remainder-4
group reproduces the archived E309 result, and check the E311 fixed-A
arc against its pinned trace using the actual input masks.

`JumpSwimSub` skips friction in neutral dry air. `X_Physics` and
`ImposeFriction` keep the accumulated force when capped. `ScrollHandler`
runs before `DoFootCheck`, which can correct Mario by one pixel at this
height. Record X before that correction, and compare the camera from
the same update. See the [verified game code](../../docs/GAME_CODE.md).

## Conditional floor and pace check

Carry at most two exact controller paths with 6789 pre-correction X
at least 473.75 and camera X361 or farther west. Rank by deeper X,
westward camera and different raw/cache/force states. For each, compare
the inherited E311 and wider E122 controller 1 inputs from 6790 through
6843, preserving controller 2 and commands. Pin the resulting full
movies from power-on in FCEUX, at most four replays through 6843. Check
the first foot correction, the camera hold, real Y128 floor, and later
Y112 shelf or direct running exit. A measured X564.125/132 approach
earns a separately bounded 7160 source-pipe continuation and actual
World 8 and playable 8-1 timing. Record the furthest observed setup
even if it misses that screen. Keep bulk data under
`local/experiments/E314/`.

## Verified result

The 63 changed native histories complete in 15,602 advances. The
restored control matches all 138 updates after the branch. The direct
control matches the pinned E311 full RAM on all 97 sampled frames.
Every changed history has the expected remainder and retains the
running position, speed, camera, and terrain through its measured 6770
start. All 64 remainders are represented. The parser replaces one old
X448/Y192 tile between 6770 and 6772. All 64 archived E309 grounded
comparisons have the same loaded terrain at 6772.

The ground calculation matches all 128 archived preparation updates.
The air calculation also matches all 17 updates on each of the pinned
E311, E309 phase-three, and wider E122 controls. The remainder-4 entry
independently reproduces E309's 174,424 advances and 4,749 contacts.

Of the 4,096 combined preparations, 2,560 keep the running jump,
leaving 838 distinct movement and camera states. The full comparison
completes **3,336,188** advances and retains 62,212 first-foot states.
All 55,044 next inputs from the remaining right-facing states after
6785 stop at the side on 6786. The deepest first-foot contact still
ties **X473.6875 at camera X361**, 1/16 pixel short of the continuation
gate. No new corner replay or timing continuation qualifies.

Fourteen modeled states reach the tied coordinate with remainders
32–84 in steps of four. The E204 archive measures 56–84 at this same
contact and E237 and E311 measure 40. The additional modeled variants
are 32, 36, 44, 48 and 52. The remainder-32 example uses 18 earlier
Right omissions for remainder 212 on 6770, then Right and Left on
6771–6772. Its exact airborne inputs are in the [compact evidence](evidence.json).

```sh
for stage in check roots screen; do
  python3 -B experiments/E314-four-two-phased-corner-prep/phases.py "$stage"
done
python3 -B experiments/E314-four-two-phased-corner-prep/phases.py report \
  | diff -u experiments/E314-four-two-phased-corner-prep/evidence.json -
```
