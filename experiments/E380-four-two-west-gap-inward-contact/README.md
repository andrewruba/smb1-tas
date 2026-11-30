# E380 · Bound an inward correction on the west bank of the first 4-2 gap

E311 reaches the intended 47/0 source pipe on 7161 and the World 8
pipe on 7711. The earlier gate needs 7160 and 7710 respectively,
then playable 8-1 on 7912 and a calibrated original-start finish.
For the ordinary source continuation, screen X564.125 at raw 40
and 132 integer camera pixels on 6843.

E370 and E375 follow first contact with the X480 east bank. The
gap also exposes the solid X448 brick from its east side. A first
inward correction there can increase the camera gap before trying
to cross to X480. E344's lower launch grid and E373's east-bank
turnaround use different starting geometry. E379 separately changes
the vertical phase with a ceiling rebound. Here A remains released
from the observed Y112 west bank through its first correction.

## Starting state and bounds

1. Use E128's pinned original-start `upper-shelf-run.fm2` at 6775,
   X445.5625/Y112, raw and cached 40, camera X333. Pin the terrain
   on both sides and reproduce the observed west foot departure,
   east support and ordinary dry acceleration. Read
   `ScrollHandler`, `DoFootCheck`, `DoPlayerSideCheck` and
   `ImpedePlayerMove`. At integer X461–467 both feet can miss
   the top when the Y sample passes 112–116. The inward foot
   samples X448 at integer player X460 or less and the left side
   at X461 or less. The latter can give a post-correction X up to
   462.9375. When both are eligible, the deep foot checks first.
2. Compare the 19 updates from 6776 through 6794. Grant up to two
   raw speed units each way, an immediate signed walking-cap drop,
   and even the low-speed ground skid in air. Allow all 256 falling
   fractions after each departure and use the possible vertical
   samples by departure age. A position may use either remembered
   direction at raw zero and may change to any admitted fraction
   at a fixed age. Keep shallow returns to Y112 on the west bank.
   Stop on a normal east-bank landing, any other first speed reset,
   or a fall past the X448 side band. The first new inward X448
   foot or side must be reached from the gap with nonpositive
   raw speed and no earlier reset. Limit the comparison to 40
   million represented moves and 500,000 positions per update.
3. For each first inward date give the farthest represented X
   and an initial fractional gap of 113.9375, even if that pair
   cannot occur together. Check E378's joint projection, with
   all later resets and support admitted. Also test the first event
   after the horizon using the geometric X ceiling and the most
   generous leave-at-cap pace bound. Keep the arithmetic limits
   and control from E378. If an early root survives, check the
   corresponding dates with the exact E363 terrain, original
   starting fraction and all movement/filter inputs except A,
   with at most five million moves and 250,000 states per layer.
   A first event that permits the actual earlier source approach
   earns a separately defined native continuation and pinned
   timing. Report any geometry or model limits explicitly.

Preserve the original two controller ports and movie commands in
any later replay. Store bulk evidence in `local/experiments/E380/`.

## Result

The ordinary movement model matches all 19 pinned control updates,
including the west departure on 6782 and the east support on 6784.
The region used by the comparison stays in the verified tile buffer.
All 256 granted vertical fractions group into eight dry profiles.
Allowing their heights to mix keeps the contact screen favorable.

The complete comparison represents **617,790** movement checks with
18,664 positions and speeds in its largest layer. The earliest
admitted inward foot and side are both on **6791**. Their farthest
post-correction positions are X461.9375 and X462.9375 respectively.
Granting the side its widest initial gap and arbitrary later resets
reaches at most **X559.3125** with the required camera separation on
6843. That is 4.8125 pixels short of X564.125. From a first correction
on 6795 or later, the forward pace bound alone reaches no farther
than X556.8125. The comparison had no state or arithmetic stop.

No root qualifies for the exact or native continuation. The result
covers a direct A-released departure with the first inward X448
correction before lower support, including shallow returns west.
Changed launch height, a prior hold or an intervening east-bank
support belongs to a different route family.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E380-four-two-west-gap-inward-contact/west_bank.py \
  | diff -u experiments/E380-four-two-west-gap-inward-contact/evidence.json -
```
