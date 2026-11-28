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
