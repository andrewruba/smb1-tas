# E239 · Catch the lower floor after the final 8-3 gap

R000 starts playable 8-4 on 15223. The previous boundary is 15202,
with the conventional ending's timer needed by 14929. E074 reaches
the final floor at full speed and E138 varies the height of the
ordinary flag grab. Those grabs still wait for the flag. E028 skips
the slide with a base clip, but the castle walk and three fireworks
put the next level 42 frames late. E060 demonstrates that a jump from
inside the lower floor can cancel both the slide and castle walk in
1-1. This experiment tests a distinct way to enter such a floor in
8-3. The clock and remaining ending tasks would still need replay.

## Measured approach and contact

Start with the original-start FCEUX-verified E074 lower route.
On 14423 Mario has left the X3232 step at X3250.4375/Y81, raw
speed 40. On 14449 he is X3315.4375/Y176. The next update reaches
the ordinary Y176 support. In the loaded row, floor tiles at both
Y208 and Y224 begin at X3328. There are no intervening solid tiles
below the upper steps on the selected falling line.

The small Mario right-foot probe adds 12 to integer X, so the
lower Y224 tile can supply Y192 support on the first crossing of
X3316 while falling through Y192–196. The right side probe adds
13 to X and can stop the motion from X3315 before that foot can
reach. `PlayerBGCollision` processes feet before sides. A single
forward update can cross both thresholds if the previous frame
stays west of X3315. A useful foot catch must be measured after
the subsequent side response. Traversal inside the floor may also
require reaching left-probe X3326 before the ordinary collision
stops another advance. Test those separately from first contact.

## Fixed controller screen

Inherit the E074 lower-tie movie through 14423. Hold Right+B except
for Left+B starting on one of 14424–14436 and held for 1–12 updates.
Coast without direction for 0, 3 or 6 updates after the brake, then
resume Right+B through 14468. Preserve all movie commands, controller
2 and unmodified rows. The resulting 468 changed histories and two
controls run through 14468 with at most 36,000 native advances. The
read-only trace covers 14446–14468. Observe first bottom-row support,
position, side response, speed, height and continued play. Preserve
one witness for an independently pinned original-start replay.

A real Y192 corner catch earns a separately defined recovery from
that measured state. Any route under the floor toward the flag must
reach the actual ending without extra offset or a life loss. Score
the correct first playable 8-4 and the calibrated displayed axe only
after the corresponding original-start FCEUX replays. A first foothold
is a movement result. Trial traces and unselected movies stay under
`local/experiments/E239/`.

```sh
python3 -B experiments/E239-eight-three-lower-floor/drop.py check
python3 -B experiments/E239-eight-three-lower-floor/drop.py play
```

## Catch results and fresh-jump comparison

The 468 changed histories and both controls completed. Seventy catch
the lower row, 62 on 14453 and eight on 14454. The strongest catches
reach X3316.4375/Y192 with raw horizontal speed zero, cache 40, and
the right side masked. Under the inherited Right+B recovery, none
reaches grounded Y192 inside the floor. Preserve the [running-cache
catch](candidates/lower-catch.fm2) and a separate walking-cache catch
at X3315.4375/Y192 with cache zero. Both are grounded on 14453 and
accept a fresh A.

A fresh short jump can clear the side check above Y184. On descent,
ordinary overlap at Y176–180 lands on the top floor. Moving right
late through Y181–191 instead invokes the invalid-foot response.
If player motion has already turned left in that band, the correction
can move Mario east without using rightward running speed. Test whether
that sequence can reach X3326 at Y192. From X3326 the left-side probe
samples the floor and runs before the right-side probe, so the previous
right-side stop no longer describes the geometry.

For each seed, press A immediately on 14454 and hold for 1, 2, 4 or
8 updates. On the first update use A with Right+B, no direction,
Left+B or Left+Right+B. Use Right+B otherwise, except for a Left+B
pulse of 1, 3 or 5 updates beginning two updates before, on, or two
or four updates after the model's first descending Y181-or-lower
sample. Keep A while the chosen hold is active. The vertical model
selects a steering window and grants no inferred terrain contact.
Each of the two 192-history batches runs through 14506 with direct
and restored controls. Limit each to 25,000 native advances. Score
actual Y192/X3326 support and retained travel from there. Any new
interior footing earns its own flag continuation and pinned replay.

```sh
for seed in fast slow; do
  python3 -B experiments/E239-eight-three-lower-floor/recovery.py check "$seed"
  python3 -B experiments/E239-eight-three-lower-floor/recovery.py play "$seed"
done
```

## Bound the falling return from a Y192 catch

Both fresh-jump batches completed. All 384 changed histories return
to the Y176 floor. None reaches another Y192 support after the jump.
Check whether simply retiming the crossing can reach the left-side
probe at integer X3326. This is a source calculation from the observed
Y192 catches and the loaded open gap and floor. It uses no new movie.

For each of the three dry jump profiles, calculate the vertical
updates for initial A holds of one through 44 updates. The first
release latches fall gravity until the next jump, and a longer hold
has the same ascent as a hold through the apex. Check the predicted
vertical motion against every pre-landing update in both recovery
batches. The probes have no head tile in this region during the rise
from Y192. The square floor starts at Y208, while the head can sample
at most Y206 on its first rising update and less on later rising
updates. The overhead blocks at X3264–3295 are above that arc.

Any descending route avoiding an ordinary landing must stay below
integer X3316 on its last Y176–180 update. After reaching X3316,
each foot check at Y181–191 either subtracts a pixel from rightward
motion or adds a pixel to nonpositive motion. Grant up to 1.5 pixels
of eastward progress on every update of that band, even when the
check clears raw speed. Grant the whole 2.5 running pixels again on
the first Y192–196 update. Compare the resulting X to the left-side
probe at X3326. If it falls short, the right-side check clears any
forward speed and moves Mario back to the west edge. On that fixed
row, the masked rightward update cannot advance until another jump.
This calculation concerns the ordinary floor and jump from Y192.
Different supports and other position-changing actors are separate.

```sh
python3 -B experiments/E239-eight-three-lower-floor/return_bound.py
```

## Verified result

Pinned FCEUX confirms the X3316.4375/Y192 catch on 14453. The
next Right+B update stops Mario again at X3315.4375. On 14455 he
loses lower support and starts falling outside the floor. The
[strongest fresh-jump return](candidates/upper-floor-return.fm2)
instead lands at X3323.25/Y176 on 14470. The two pinned movies
agree with all 2,048 RAM bytes on 77 overlapping native frames.

The vertical calculation agrees with 7,680 native pre-landing
updates. Each dry jump profile allows at most three Y181–191
updates on the descending return from Y192. With the granted
eastward motion, the farthest X on the first lower support is
3322.9375. The X3326 probe remains **3.0625 pixels away** even
under those assumptions. This eliminates the tested approach's
ordinary jump from the observed shelf as a way to traverse the
lower floor. None of the 852 changed inputs reaches the lower
interior or qualifies for a flag continuation.

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E239-eight-three-lower-floor/candidates/lower-catch.fm2 \
  --out local/experiments/E239/fceux-lower-catch-001 --start 14423 --end 14468
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E239-eight-three-lower-floor/candidates/upper-floor-return.fm2 \
  --out local/experiments/E239/fceux-upper-return-001 --start 14453 --end 14506
python3 -B experiments/E239-eight-three-lower-floor/catalog.py \
  | diff -u experiments/E239-eight-three-lower-floor/evidence.json -
```
