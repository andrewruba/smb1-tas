# E493 · Carry the faster gap-122 shore to the 4-2 source

R000 is the timing reference. E492 reaches the dry shore at
X1108.4375/Y176/raw 40 on 7055, 61/16 pixels ahead of E489 at
the same checkpoint. Its camera gap is 122. Normal scrolling
at X1339 crosses camera X1216, before the foot can enter the
47/0 source at X1348. The additional pace might cover the cost
of a west-side stop before that crossing. E445 and E481 supply
previously measured running jumps from the shore. Their plant
allocation differs, so measure the new route's plant directly.

## Bounds

1. Authenticate the E492 candidate and original-start FCEUX
   shore samples. Verify X and camera against the inherited
   native 7051–7055 samples. Check the verified stock feet,
   side, scrolling and pipe-entry order. From X1108.4375 grant
   a full 40 raw per ordinary update and every possible first
   west reset before or at the camera ceiling. Bound corrected X
   and grant two raw units of acceleration per remaining update.
   Treat this as a single west reset screen. Allow untested
   actor motion and other reset sequences separately.
2. Start after the actual grounded state on 7051. Use Right+B
   and A on 7054–7060 for 23, 25, 27, 29, 30 or 32 updates.
   Compare at most 42 histories to 7089. Preserve the same movie
   start, original commands and controller 2 throughout. Keep
   up to four distinct live raw-40 leaders ranked by X, camera,
   and differing vertical force or support.
3. Use ordinary Right+B, with a fresh A on 7094–7099 held for
   6, 12, 16, 18, 20, 24 or 29 updates. Compare Right+B and
   Left+B on the immediately preceding update. Branch each of
   the at most four leads at 7089. Allow up to 336 changed
   histories and 62,000 native moves across both stages. Inspect
   near and tall pipe position, safe X, allocation of the X1352
   plant, held camera, and the actual approaching height.
4. If a real live 47/0 mouth with camera X1216 or earlier
   is observed by 7160, try Down alone on that frame and its
   predecessor or successor within the deadline. Verify 47/0
   through descent, World 8 by 7710, playable 8-1 by 7912 and
   the calibrated original-start displayed axe. Otherwise pin
   one distinct useful near-source state from original start,
   provided it survives at least to the camera threshold or
   makes the pace-eligible hold. Keep raw data under ignored
   `local/experiments/E493/`.

5. If the first grid's leading near phases lack footing for a
   fresh tall-pipe jump, measure support directly. Test near A
   on 7054–7059 for 29–32 updates, with Right+B afterward.
   Inspect 7093–7099 for grounded Y112, raw 40 and X1205 or
   farther. Preserve up to six actual launch states, favoring
   distinct dates and uninterrupted running pace. Use fresh A
   on the update after the measured support, held 6, 12, 18,
   20, 24 or 29 updates, with normal Right+B through 7163.
   Allow 24 support histories, 36 retimed source histories and
   25,000 additional native moves, including restored controls.

## Results

Without any hold, 122 camera pixels allow X1338.9375 at
camera X1216. The 104-date single-west-reset screen allows
only 7146 and 7147. It grants the cap immediately before a
one-pixel west correction, then two raw units of acceleration
per update. The optimistic 7160 results are X1348.0625 and
X1348.8125 respectively. Actual terrain and ordinary acceleration
still have to realize those allowances.

The 41 distinct initial near histories yield 36 raw-40 states.
The four selected phases are descending too low for the next
fresh jump. Across their 336 continuations the greatest safe
X is X1234.9375. The initial pair of stages uses 62,497 native
moves including the full restored prefixes, 497 above the
initial allocation. The limits on changed histories hold.

The direct footing checks find 85 grounded observations across
24 histories. A31 on 7054 reaches X1205.9375/Y112 at raw 40 on
7094 and supplies six distinct tall-jump dates. The 36 retimed
histories reach the camera threshold ten times. Five safe stops
occur in the final corridor. Their dates are 7145, 7152, 7153 and
7159, outside the single-reset pace window. The follow-up uses
19,606 native moves. No 47/0 mouth earns a Down replay.

The [retained movie](candidates/fast-gap-122-source.fm2) uses
A20 on 7097. Its first shallow source footing is on 7146 at
X1335.9375/Y128 and raw 40. On 7147 it reaches **X1338.4375**
with camera X1216 and destination 47/0, still 9.5625 pixels
short of the mouth. The camera passes the ceiling on 7148.
The destination switches to 66/8 on 7149, when the source plant
catches Mario. The plant first occupies its slot on 7058.
Original-start FCEUX matches all 47 native samples.

[Compact evidence](evidence.json)

```sh
set -o pipefail
python3 -B experiments/E493-four-two-fast-gap-122-source/source.py \
  | diff -u experiments/E493-four-two-fast-gap-122-source/evidence.json -
```
