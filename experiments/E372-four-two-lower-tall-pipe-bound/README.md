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
