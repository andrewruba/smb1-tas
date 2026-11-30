# E399 · Bump the underside of the second 4-2 brick strip

R000 is the parent. The known correct 4-2 source entry on 7161
reaches the World 8 pipe on 7711. The target is the correct
source on 7160, the World 8 pipe by 7710 and playable 8-1 by
7912, followed by a faster original-start displayed axe.

E382 ends a second-strip trajectory at a head contact or shallow
landing. Its closest ordinary ascending-stop route is 1/8 pixel
short of the 132-pixel hold. E389 bounds two westward stops and
checks a fresh jump from shallow Y112 support. A different late
jump from below the strip can first bump its underside while
still carrying speed, or bump it immediately after a side stop.
The head response changes vertical speed before the feet sample
on the same update. That could add time in the band where a foot
or side probe renews the camera hold.

## Bounded comparison

1. Use the pinned E130 `fast-descent.fm2` through 6921 at
   X810.5625/Y176, raw and cached 40, camera X698. Check its
   original-start and ROM hashes, the three E382 pinned controls,
   and the actual loaded tile rows from X800 through X944. Read
   `CheckForJumping`, `HeadChk`, `CheckForSolidMTiles`,
   `PlayerHeadCollision`, `BumpBlock`, `DoFootCheck`,
   `DoPlayerSideCheck` and `ImpedePlayerMove` in verified PRG0.
   Check which underside tiles can bump and whether `$23` still
   participates in player collision. Count head events distinct
   from standing landings and descending side responses.
2. Compare the geometric head sample on 6928–6960 against
   exact dry vertical profiles from 6922–6944 at each of the
   three launch classes and A holds through 35. Grant every
   rightward position under the pace cap until the first head
   or side response. Run a native scout for at most 720 distinct
   masks from the E130 start. Give preference to the first
   geometry that can produce a changed vertical arc and to
   actual short brakes around such a head check. Vary the A
   date and hold, one ground preparation and one earlier or
   later Left+B brake. Keep any observed first head and any
   preceding stop separately. Cap at 52,000 native advances
   through 6982. First verify the unchanged restoration and
   pin up to two changed head-contact witnesses from power-on.
3. From each distinct observed head state, grant a favorable
   continuation at the real camera, side timer and signed raw
   speed. Give both head velocities if the stored trace does
   not distinguish the bump and bounce-timer path. Use the
   actual foot and side order and two-unit friction bound.
   Allow arbitrary force phase, any dry input and favorable
   ordinary floor support. Keep continuations after the head
   separate from completely unobserved head states. Compare
   the first and last possible contact frame with the joint
   X911.625/raw40/gap132 bridge gate. Cap the post-head screen
   at eight million movement checks, 150,000 states per layer
   and 250,000 relaxed position or vertical checks. An
   unsupported metatile, unmodeled landing or cap is reported.
4. A modeled joint pass earns up to 256 changed controller
   continuations from its actual native root, at most 24,000
   additional native advances, and a pinned original-start
   replay of any qualified bridge. Use only controller input
   edits, keeping both simultaneous direction pairs, controller
   2 and movie commands. A verified bridge earns a source-pipe
   and World 8 playback with calibrated full finish if earlier.

Use the native bounded harness for the changed-input scout and
a focused script for the source-guided placement and scoring.
Keep bulk evidence under ignored `local/experiments/E399/`.

## Results

The geometric comparison checks 2,415 launch profiles and 51,030
vertical samples. The full-speed position ceiling permits a head
sample as early as 6940. The 675 changed native movies and restored
control complete in 48,218 advances. The scout records 342 first
underside bumps, on 6940–6952. Eighteen also reset the side timer
on the head update. The `$C0` and `$C1` tiles use `BumpBlock` and
write `$23` to the block buffer. `$23` remains a blocking player
foot and side sample in the verified branch order.

| Pinned witness | Head frame | X / Y | Raw X speed | Camera | Side timer |
| --- | ---: | --- | ---: | ---: | ---: |
| `j6930-h4-p0-none` | 6940 | 858.0625 / 138 | 40 | 746 | 0 |
| [Head and west stop](candidates/head-and-west-stop.fm2) | 6940 | 857.0625 / 133 | 0 | 746 | 16 |

Both original-start FCEUX replays match all 62 native full-RAM
samples. The 27 checked post-bump descent updates also match
the stock gravity and floor snap. The first minimal-Qt replay
produced no trace and timed out. The identical input completed
under offscreen Qt, as did the second witness.

All 180 distinct observed head states finish the continuation
screen. It checks 1,410 relaxed movements and 2,364 scalar
vertical samples, finds 162 west resets and admits no eastward
reset. After the current descent, the earliest fresh jump could
return to the side band on 6963. A reset that late cannot recover
raw 40 by 6982. The best projected recovery reaches **124.875
pixels of camera separation**, with enough forward pace in
isolation. The best running native bump history reaches
X915.875 at camera X795, with 120 integer pixels. No observed
bump leads to a bridge that qualifies for a pipe replay. The
model bounds the recorded head states and their continuations.
The earliest cap-position geometry does not by itself establish
a playable head contact at Y126.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
mkdir -p local/experiments/E399
python3 -B experiments/E399-four-two-second-strip-head/head.py geometry \
  > local/experiments/E399/geometry.json
python3 -B experiments/E399-four-two-second-strip-head/head.py scout
for witness in j6930-h4-p0-none j6931-h8-p0-none; do
  QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
    python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
    --movie "local/experiments/E399/scout-001/candidates/$witness.fm2" \
    --out "local/experiments/E399/replay-$witness" --start 6921 --end 6982
done
python3 -B experiments/E399-four-two-second-strip-head/recover.py \
  | diff -u experiments/E399-four-two-second-strip-head/evidence.json -
```
