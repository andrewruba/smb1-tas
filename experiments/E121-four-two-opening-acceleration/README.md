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

## Carry result and new clip jump timing

The [faster launch](candidates/faster-opening.fm2) reaches
raw 40 on 6632, two updates earlier than E117. At 6636 it
matches the modeled X98.0625. It lands across the gap on
6680, two updates earlier, and takes the first clip jump
on 6774 from X443.0625 with raw speed 40. It is 1.4375
pixels farther right than E117 at this launch. The inherited
jump then hits the wall too low and loses the clip. None of
the original 240 carries reaches the recovered clip with
both a lead and sufficient camera separation.

Use the exact `j6625-last6654-shift1-right` and `j6625-last6654-shift1-model`
movie prefixes through 6770. The 6633–6636 Right choice changes
force while keeping the early position lead. Run Right+B
before a fresh jump on 6772–6775, optionally using Left+B on
the preceding update. Hold A for 10–12 updates. Use B-only
for the first 1–3 jump updates, then Left+B for 7–9 updates,
then Right+B. Independently use two Left+B updates beginning
on 6789–6792 followed by B-only through 6802. That last pulse
tests the inbound contact direction. Preserve the selected A
hold on all edited updates. The inherited clip starts its
exit jump on 6799. This scout retains floor contacts before
any new exit jump, so it can distinguish a changed collision
from an accidentally mistimed recovery.

Use 864 histories per prefix, one direct parent, and one
restored control per batch. The limit is 68,964 advances.
Measure high contact and the Y128 foothold. Compare actual
X, camera and completion of the first clip with E117 at 6798,
X480.5625, camera 361. A geometry lead earns an exit and later
pipe continuation. An earlier full-speed opening is still a
scoped result if the edited clip cannot carry it forward.

```sh
for phase in right model; do
  python3 experiments/E121-four-two-opening-acceleration/clip.py "$phase" --check
  python3 experiments/E121-four-two-opening-acceleration/clip.py "$phase"
done
```

## Earlier foothold and fixed recovery test

The [retuned contact](candidates/earlier-clip-floor.fm2) starts
the clip jump on 6773. The model-phase prefix touches the top
on 6789 at X472.125/Y118, then holds the camera at 361 during
the inward corrections. It lands at X479/Y128 on 6796. On the
usual prior-exit frame 6798 it is at X481, 7/16 pixel ahead of
E117 at the same camera position. Leaving two updates earlier
could carry more horizontal progress but would start with less
camera separation. Measure both parts of that tradeoff.

Use this exact original-start movie through 6796. Test exit A
on 6797–6801, with one, two or four held updates. Use B-only
before departure and Right+B afterward. On the 17th–20th
update after departure use Left+B to prepare the second jump.
Use Right+B+A on the next update and hold A for one or two
updates. Continue Right+B through the handoff to the E117
middle route. Copy that route starting with its 6837 update,
shifted by the exit's offset from 6799 plus −1, 0 or 1. Once
the E117 donor reaches its 7152 setup, use Right+B until the
scout horizon. Do not copy its later pipe controls in this test.

This is 360 histories plus the automatic parent and restored
comparison, with a ceiling of 135,668 frame advances. Measure
the X and camera pair at the settled 6843 benchmark and again
at 7152. A live competitive position with the required
separation earns a separately defined approach and Down test.

```sh
python3 experiments/E121-four-two-opening-acceleration/recover.py --check
python3 experiments/E121-four-two-opening-acceleration/recover.py
```

## Leading approach and Down screen

An earlier exit reaches X1336.0625 on 7152 but keeps only
129 integer pixels of separation. The [balanced recovery](candidates/leading-source-approach.fm2)
uses the usual 6799 exit and reaches X1332.125/Y128 on 7152,
7/16 pixel ahead of E117. It is already grounded, with raw
speed 40, force 184, camera 1200 and destination 47/0.

From the exact pinned after-frame state, use the existing
ordinary ground movement calculation with Left, Right, B,
Down and Up through 7162. Update the camera by each positive
integer pixel, matching the normal scroll at relative X≥112.
Keep X on the flat top and camera at or below 1216. A Down
hit requires no horizontal buttons while grounded, integer
X1348–1356 and zero current integer scroll. Rank the first
such inputs and replay up to 48 within the bounded harness
through actual warp-room control. The arithmetic is limited
to ordinary ground movement and leaves any plant or special
contact to the emulator. Stop if it finds no candidate or
reaches 150,000 active states or five million transitions.

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E121-four-two-opening-acceleration/candidates/leading-source-approach.fm2 \
  --out local/experiments/E121/fceux-approach-001 --start 6796 --end 7152
python3 experiments/E121-four-two-opening-acceleration/pipe.py > local/experiments/E121/pipe-model.json
python3 experiments/E121-four-two-opening-acceleration/pipe.py --replay
```

## Verified outcome

All 2,328 fixed controller histories and four restoration
comparisons completed. Pinned FCEUX from power-on verifies
full speed on 6632, the far-side floor on 6680, the retuned
clip floor on 6796, and X1332.125/Y128 at raw speed 40 on
7152. All 54 overlapping native snapshots match full internal
RAM. The approach retains 132 integer pixels of separation.

The [Down screen](evidence.json) evaluated 4,249,031 ordinary
ground transitions. It finds no zero-scroll Down entry from
that grounded approach through 7162, so no modeled input earns
a pipe replay. This result covers the exact retained approach
with ordinary flat-top movement. It leaves changed air or
collision states outside the calculation. No earlier warp-room
arrival, transition or displayed finish has been measured.

```sh
python3 experiments/E121-four-two-opening-acceleration/catalog.py
```
