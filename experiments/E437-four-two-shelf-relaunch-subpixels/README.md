# E437 · Bank fractional position across the 4-2 first shelf relaunch

Use the [E311 transfer](../E311-four-two-native-remake-start/candidates/remake-from-r000.fm2)
from the original start, with R000 as the record reference. The control
first lands at X496/Y112 on 6814 with camera X364, raw speed 24,
force 208, and facing 3. Its relaunch reaches X563.5 at raw 40 with
132 integer camera pixels of separation on 6843. The E424 source
pipe bound needs X564.125 and at least that camera separation on
6843. Score each retained sixteenth independently before that
timing target.

## Hypothesis and bounds

The stock airborne speed cap can keep the same step while changing
the fractional force on the 6813 or 6814 approach. On the ground,
`X_Physics` chooses the walking or running adder, then
`OnGroundStateSub` sets facing before friction. A fresh jump can
instead preserve the previous facing and use the larger airborne
adder when facing and movement differ. Small changes to both sides
of that landing may improve the 6815–6824 climb to raw speed 40 even
if changing either side alone loses position. `ScrollHandler` runs
before background collision. Watch X and camera together.

E286 varies neighboring airborne pairs, and E316 carries fixed shelf
releases. E349 compares the observed E311 floor with exact static
terrain and prunes histories below the full timing target. This pass
uses the actual NES game through the launch and possible changed
contact, keeping smaller position gains that miss the earlier pipe gate.

1. Start after 6812 in the pinned E311 trace at X493/Y109, camera
   X361, raw and cached speed 24, force 48, facing 3, side timer 1.
   Verify all inherited/restored samples through 6857. Compare
   each of seven alternate horizontal/B masks on one update from
   6813 through 6824, holding that row's A and Up/Down constant.
2. Combine independent airborne Right+B or B-only choices on
   6813–6814 with four horizontal choices on 6815–6816 (B on)
   and a one-update A launch on 6816, 6817 or 6818 with Right+B.
   If a single edit finds a gain outside the paired grid, compare
   up to eight distinct gain pairs in a separate batch. Allow at
   most 290 changed histories and 25,000 total native advances.
   All controller 2 inputs, commands and unedited rows are
   inherited. Opposing directions remain available.
3. Measure the first live ground contact, first raw-40 update,
   and X, camera and separation on 6814, 6824, 6843 and 6857.
   At 6843 require raw 40, live play and at least 132 integer
   pixels of separation for a banked position gain. If a one-row
   lead briefly survives, record where it disappears. Replay up
   to two useful survivors from the original start in pinned
   FCEUX. X564.125 with the required separation earns a bounded
   source-brake comparison for preserved 47/0 on 7160, the
   World 8 pipe on 7710, playable 8-1 on 7912 and the calibrated
   displayed axe. Keep bulk traces under ignored local evidence.

## Results

The native batch ran 84 one-row schedules and 135 coupled
schedules in 16,757 NES updates. All 46 unchanged RAM samples
match the pinned original-start E311 trace. Ten histories show
a positive same-frame position difference while retaining at
least 132 integer camera pixels. Both positive one-row edits are
on 6816, so there is no pair of independent one-row wins to test.

Changing Left+B to Right alone on 6816 moves Mario **1/16 pixel**
farther east immediately. The lead is **2/16** on 6817–6818,
returns to **1/16** on 6819 and is gone on 6820. The edit leaves
Mario facing east before the jump and gives up the opposite-facing
air acceleration. Raw speed reaches 40 on 6831 rather than 6824.
Pinned original-start FCEUX matches all 46 native RAM samples for
this comparison. Two Qt offscreen starts timed out without rows.
The same tape completed under minimal Qt, which the replay script
now uses by default.

Of 124 histories with live raw 40 and at least 132 camera pixels
on 6843, the best ties E311's **X563.5**. The best qualified
position also ties the control on 6857 at X598.5. The source line
still needs 10/16 pixel, and no trial qualified for source or
full-run timing. The 6816 recipe is included in the compact
evidence. Its generated movie stays with the local trial outputs.

[Evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
python3 -B experiments/E437-four-two-shelf-relaunch-subpixels/relaunch.py \
  | diff -u experiments/E437-four-two-shelf-relaunch-subpixels/evidence.json -
```
