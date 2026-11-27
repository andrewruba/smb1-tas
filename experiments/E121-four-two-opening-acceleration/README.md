# E121 · Check for a faster opening before the 4-2 clips

R000 remains at 17,868 displayed frames. E117 reaches the
correct 4-2 source pipe on 7162 and the World 8 pipe on 7712.
A source-pipe lead that survives the same warp-room route
could reach the conditional World 8 entry gate on 7710.
Score playable 8-1 and the displayed finish from power-on.

## Why test the opening

At 7145 E071 reaches the source pipe area 19.25 pixels ahead
of E117, but carries ten fewer integer pixels of camera
separation. The saved lower-lip poses start at X1332.4375
with speed zero on 7145. Even granting a one-pixel correction
on each of the 15 remaining updates, that only reaches
X1347.4375 on 7160. Mixing shorter accelerating runs with
those speed resets does not make the optimistic bound larger.

From 6843 to 7152 the E117 original-start trace loses just
1/16 pixel relative to uninterrupted cap speed. Thus a useful
ordinary forward lead needs to start before the recovered clip.
E117 starts normal 4-2 on 6584 at X40/Y48 during a fall, with
no horizontal speed. It first lands on 6618 at X62.3125 and
raw speed 20. It uses Left+B on 6625 and a fresh Right+B+A
on 6626, before the first gap. A different initial force or
different point to move from ground to air might reach the
speed cap earlier while keeping enough forward progress.

## Finite opening screen

Use the [E117 standard return](../E117-four-two-interleaved-source-brake/candidates/verified-standard-return.fm2).
Read the full stock-game observations from 6584 through 6683
in pinned FCEUX. Verify the movie, ROM, observer and emulator
hashes against that replay's manifest. Compare E108's verified
PRG0 horizontal step with the actual input and ground/air choice
on every update 6585–6636, including the first landing and jump.

Replay the horizontal calculation from 6584 through 6636.
In the first fall, keep the observed airborne movement through
6618. The loaded collision map gives a flat floor for the
ordinary forward motion there. Then test all Left/Right combinations,
B, Down and Up. Allow a fresh jump on any update from 6619
through 6636, choosing airborne dispatch starting on that update.
The Down filter still sees the pre-jump ground state. Keep the
jump airborne for the remainder of the screen. The earliest
ordinary short jump has time to rise and fall back to the same
floor only after this horizon. Track the cached speed, facing,
motion direction, force and running state. For identical retained
horizontal states and jump status, keep the furthest east X. This
dominance applies only to the translation-invariant horizontal
calculation. It excludes enemy, wall and geometry interactions.

The first calculation exceeded the 50,000-state ceiling before
producing an endpoint. Keep the ceilings of 50,000 states and
30 million evaluated transitions. Remove a branch only when
it cannot match the actual X at 6636 even with a free reset of
negative speed to zero, two raw speed units per update, and
caps of 24 during the initial fall and 40 afterward. Those
choices give an upper bound on ordinary forward progress in
the verified horizontal model. Intermediate maxima refer to
the retained set. Keep the fastest retained history for each
launch time with a surviving lead. If a model result leads the actual route, sample
the strongest controller schedules in the original game and
check whether the lead survives the first gap and first offset
clip. A short-lived gain that is lost by the cap is only a local
observation. The original game, all movie commands and controller
2 remain intact.

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E117-four-two-interleaved-source-brake/candidates/verified-standard-return.fm2 \
  --out local/experiments/E121/fceux-control-001 --start 6584 --end 6683
python3 experiments/E121-four-two-opening-acceleration/opening.py
```

Full observations stay in `local/experiments/E121/`.

## Modeled launch and bounded first-clip transfer

The [calculation](model-evidence.json) matches all 52 observed
horizontal updates. After 49,813 transitions it finds five
launch times with a position lead on 6636. The strongest
starts A one update earlier on 6625 and reaches X98.0625 at
raw speed 40, 1.3125 pixels ahead of E117. It uses Left+Right
on 6619, Right+B on 6620, Left+Right on 6621–6622, Right on
6623 and Left on 6624. This enters the running jump with
the opposite facing already prepared. The other starts gain
at most 0.9375 pixel at the same checkpoint.

Use exactly one modeled controller history for each of the
five launch times through 6636. Keep A held from its launch
through a selected last-A frame on 6654–6661. Use Right+B
for other updates after 6636. On capped frames 6633–6636
either keep each model input or add Right to the neutral
model inputs, preserving A. This tests whether the changed
fractional phase still works at the later clip.

Copy the E117 jump sequence starting on 6683 either one
update earlier, as recorded, or one update later through
6845. Preserve commands, controller 2 and all other rows.
These 240 histories, one automatic control and one restore
comparison allow at most 69,746 native advances. Measure
actual speed-cap position, first far-side floor and the
first clip's X, raw speed and camera separation at 6843.
A real leading settled clip recovery earns a separately
defined 4-2 continuation. Replay the best surviving lead
from the original start in pinned FCEUX at the relevant
checkpoint. Keep geometry and position distinct.

```sh
python3 experiments/E121-four-two-opening-acceleration/carry.py --check
python3 experiments/E121-four-two-opening-acceleration/carry.py
```
