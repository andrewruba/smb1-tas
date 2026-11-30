# E372 · Bound the first Y96 support inside the 4-2 tall pipe

E311 takes the correct source pipe on 7161, enters the World 8
pipe on 7711 and starts playable 8-1 on 7933. The ordinary
earlier source approach needs X1336.625 at raw 40 with 132 integer
camera pixels on 7152. An improvement requires correct source
destination 47/0 through descent, World 8 entry by 7710, playable
8-1 by 7912 and the calibrated original-start displayed axe.

## Starting state and source hypothesis

Use E326's pinned original-start [clean ledge](../E326-four-two-early-near-pipe-rebound/candidates/earlier-ledge.fm2)
on 7079 at X1205.5625/Y112, raw and cached speed 40 and camera
X1093. E328 compares short dry A releases. Its pinned
[deep foot](../E328-four-two-deep-tall-pipe-foot/candidates/deep-foot.fm2)
moves inward three times, then lands at X1238.375/Y96 on 7096.
The sustained inward side probe requires integer X1246.
The question is whether a different nominal dry release can
produce a long enough deep-foot chain before that first Y96
support. The earlier read-only source inspection predicts a
deficit even with an optimistically slow descent. Reproduce the
bound and verify the entry assumptions with retained controls.

## Verification bounds

1. Check the movie and trace hashes for both named original-start
   FCEUX controls. Read the loaded pipe and west ledge in the
   retained RAM or the E042 tall-pipe geometry. Match all five
   E328 foot samples on 7092–7096 with the small-Mario X+3/X+12
   foot probes, depth nibble, incoming motion, X correction and
   ground snap. Check the source's ascending and descending
   branches, left-before-right side checks, speed reset and
   raw acceleration ceiling. Compare E327's prior Y80 body
   support as a shallower collision control.
2. On the ordinary west-side route to a first Y96 support,
   admit every stock dry jump class and any A hold or release
   from the Y112 ledge. Do not add an earlier support or an
   independent relaunch. For any arc above the pipe side,
   check whether a descending Y80–84 foot sample forces the
   earlier Y80 support or leaves Mario west of the pipe. For
   every later first-foot entry, bound the largest X before
   the first inward correction using the side threshold and
   the actual speed reset. Include a west withdrawal or a
   no-contact update during the lower band.
3. Give the first descending Y85–95 sample the earliest Y,
   zero vertical speed and fractions, and the slowest stock
   dry falling force. Apply the integer gravity recurrence
   through the first out-of-band update. Compare the largest
   number of available inward corrections, granting one full
   east pixel each, then give the first shallow sample the
   maximum ordinary update after the speed reset. Check the
   exact sixteenth-pixel margin against the X1246 inward side.
   Use at most 32 vertical steps in the check. The estimate
   does not assign a cost to reaching the starting pose.
4. Use only the archived emulator results and the arithmetic
   above. A relaxed pose at the actual inward probe would
   require a separately defined bounded first-input scout,
   followed by a live 7152 pace and camera check and the
   ordinary timing verification. If the relaxed bound misses,
   retain the deficit and stop. A new jump from a west-side
   foothold or a first approach from the east is outside this
   test. Keep source evidence small and any raw traces local.

## Result

The controls match full RAM on the common 7079 start. The loaded
map agrees on 25 tall-pipe and adjacent tiles. The five pinned
E328 foot checks reproduce the right-foot tile, depth, first
westward correction, three inward corrections and the final
Y96 snap with a westward side correction. E327 independently
confirms a shallower snap and an inward side correction on
frame 7100, when Mario samples X1246.375/Y80 and ends at
X1247.375/Y80.

The first ordinary west-side Y96 support remains **7/16 pixel
short** of the inward side probe under the relaxed comparison.

| Part of the comparison | Best permitted state |
| --- | --- |
| Arrive at the west face | The right side first sees the pipe at X1235. A raw-40 step from X1234.9375 can sample X1237.4375. The west correction puts Mario at most at X1236.4375 and resets his raw speed. |
| Descend through Y85–95 | Grant Y85 and zero downward speed and fractions for the first sample. The minimum dry fall force of 96 gives subsequent Y values 85, 85, 86, 87, 88, 90, 92 and 95 before reaching 98. Nine full inward corrections give X1245.4375. |
| Sample the first Y96 support | The final deep correction leaves raw speed zero. Grant the maximum two raw speed units on the shallow update. This samples X1245.5625 before side collision. The left probe needs integer X1246. |

On a dry arc that went above the west side probe, a descending
Y80–84 sample with a foot still inside the pipe forces the
earlier Y80 support. A westward miss must keep the right foot
outside the pipe at that sample. The side probe then restores
the same west-face limit for the lower contact. An arc that
never clears the west side already encounters that limit.
Dry falling steps are at most five pixels, which leaves a
shallow-sample opportunity in both vertical bands.

A missed foot during the lower band leaves Mario west of
X1236. Even granting immediate full east speed to return, the
first reentry consumes an update and resets him at or west of
X1237.4375. The remaining corrections and shallow movement
reach at most X1244.5625. Waiting until the shallow sample to
return reaches at most X1238.4375.

No route in this family reaches the side needed to continue
the inward camera hold. No new controller inputs were tested.
A fresh jump from a west-side Y96 foothold and an approach
from the east remain outside this comparison.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E372-four-two-lower-tall-pipe-bound/lower.py \
  | diff -u experiments/E372-four-two-lower-tall-pipe-bound/evidence.json -
```
