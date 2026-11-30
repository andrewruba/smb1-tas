# E386 · Check running-speed first-shelf head bumps in 4-2

E311 reaches the intended source pipe 47/0 on 7161 and the World 8
pipe on 7711. Aim for source entry on 7160, World 8 on 7710 and
playable 8-1 on 7912, with the calibrated displayed axe measured
from power-on. Screen the ordinary forward carry at X564.125,
raw 40 and 132 integer camera pixels on 6843.

E353 catches the first mutable ceiling head hit during the E349
shelf carry. It groups by root, date, tile and height before native
replay. Its closest early hit is X493.3125/Y77 at raw 24, camera
X361, on 6813. The nominal cap line still has enough X, but a dry
jump with cached speed 24 cannot reach raw 25 in air. A first head
hit with running speed could change the drop back to the shelf
without paying that walking-speed delay. Different horizontal
states hidden within an E353 group remain to be checked.

## Starting states and bounded comparison

1. Use E349's three original-start roots on 6796 and the distinct
   E339 phase roots found by its joint carry. Validate those snapshots
   and loaded terrain. Match the pinned E353 earliest head hit and
   the distinct native head states archived in its report. Read
   stock `X_Physics`, `JumpSwimSub`, `PlayerHeadCollision`,
   `BumpBlock` and `DoFootCheck`. A real small-player bump sets vy
   to zero and preserves the vertical force, fraction and horizontal
   motion. The X496/Y80 ordinary brick loses its metatile while the
   block bounces. Check the temporary tile and the real bounce timer.
2. Run the E349 static predecessor graph from 6796 to 6816 with its
   effective controller masks, retaining complete movement, camera
   and collision state. Use E378's generous combined projection on
   ordinary states. At a first head hit check the sampled tile and
   incoming dry motion. This comparison admits the first normal
   X496/Y80 bump on 6812–6816. Register other first head contacts as
   outside scope. Use the collision and motion outcome from the
   verified ordered step, replacing its stock solid-head vy with
   the verified vy zero. The actual bounce timer has expired before
   this window. Deduplicate identical outcomes, retaining raw and
   cached speed, force, fraction, input edge, sides and camera.
   Allow at most 14 distinct starting roots, 12 million modeled
   movements total and 300,000 states per layer. Record any cap.
3. For each head outcome, calculate the first possible shallow Y112
   support from its actual y, vertical force and fraction. Verify the
   tiles between the bump and that support. Grant the cap of 24 while
   airborne if raw and cached speed cannot enable running, and cap
   40 otherwise. Grant the current camera gap or ordinary gap 112,
   whichever is larger, plus the full favorable movement during the
   remaining hold. Allow support as soon as it can occur and then
   use E378's maximum raw acceleration and remaining hold. If a
   probe could cause an earlier speed reset, either account for it
   with a generous projection or report the branch separately.
   Check the joint pace bound before grouping distinct head phases.
4. A surviving full motion state earns at most 12 bounded native
   continuations, up to 15,000 advances and one pinned useful
   diagnostic. Reuse the original predecessor input through the
   bump, then compare the actual dry fall, first shelf support and
   ordinary carry. Only a real 6843 pass earns the earlier source
   and World 8 timing continuation. Keep simultaneous directions,
   original movie commands and controller 2. Store bulk outputs
   under ignored `local/experiments/E386/`.

## Result

The head-motion conversion agrees with all five E353 native bump
controls, including the full two-update neighborhood of the pinned
6813 hit. The 14 starting roots complete **664,688** movement checks.
The broad predecessor bound leaves **276** distinct first head
outcomes, and none qualifies for running speed in air. Their
descent corridors match the verified map with no earlier side or
foot correction.

The best favorable carry begins the bump on **6814** at X496/Y77,
raw and cached speed 24, with camera X364. Granting the first Y112
support on 6826 and the maximum subsequent acceleration and hold
reaches only **X552.75** on 6843, 11.375 pixels short of X564.125.
The arithmetic completes without a cap or fallback, and no head
state qualifies for native continuation. This covers the named
starting roots and the X496/Y80 first-bump window. It does not
make a claim about different ceiling tiles or later bumps.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E386-four-two-running-ceiling-bump/shelf_bump.py \
  | diff -u experiments/E386-four-two-running-ceiling-bump/evidence.json -
```
