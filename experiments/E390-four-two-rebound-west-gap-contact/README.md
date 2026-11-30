# E390 · Check a ceiling rebound into the west side of the first 4-2 gap

The intended source entry on 7161 reaches World 8 on 7711 and
playable 8-1 on 7933. An earlier boundary needs an intended 47/0
entry by 7160, World 8 by 7710, playable 8-1 by 7912 and a calibrated
original-start axe for any full-run gain. Screen the standard carry
at X564.125, raw 40 and 132 camera pixels on 6843.

E380's first west-bank inward correction is too late after a dry
walk-off. E378 and E379 show that rebounding off the upper ceiling
lets the player approach the narrow gap while already falling.
Those scouts target the X480 east bank. A direct rebound that
brakes and returns to the X448 west bank can instead deliver its
first eastward correction sooner than the ordinary walk-off.

## Bounded comparison

1. Use the pinned E128 upper-shelf movie after 6758 at X403.0625,
   Y112, raw and cached 40 and camera X291. Verify the same E378
   and E379 rebound controls, including a real stock head hit,
   the cleared player's Y speed and the retained fraction. Verify
   the continuous ceiling in the relevant loaded columns and the
   foot and side probes at both gap banks. Use the stock source
   for signed movement, `BumpBlock`, `DoFootCheck` and
   `DoPlayerSideCheck`.
2. Grant all compatible horizontal input effects from 6759. Start
   one fresh dry jump from Y112 on any update on 6759–6777. Use
   all three speed classes and held-A profiles 1–35 or through
   saturation. Before launch, grant two raw speed units per update,
   grounded low-speed skid and an immediate walking-cap drop.
   In air, allow all two-unit changes within the stock air cap
   selected by the incoming cached speed, including coasting.
   Use the checked head hit to set vertical speed zero and retain
   the phase. No prior horizontal reset is needed in this family.
   Grant unimpeded horizontal travel before the target contact
   and end at the first shallow landing on either bank, any other
   first resetting collision during the gap contact, or Y136.
   The branch must cross the Y112–116 foot band with both feet in
   air before trying an incoming nonpositive raw speed at the
   west bank on 6782–6794. At zero raw allow either moving
   direction. Compare both the deep foot and inward left-side
   sample at X448 with feet before sides. Discard an earlier
   position only when the remaining raw-40 steps cannot reach the
   gap before that shallow sample. Use up to 15 million represented
   moves and 200,000 states per layer. Report any limits.
3. For each admitted inward date grant its strongest post-contact
   X and the generous E380 starting gap of 113.9375. Use E378's
   joint projection with additional resets and favorable support.
   Use the known late E380 bound beyond 6794. A projected survivor
   earns at most 96 native controller histories and 18,000 advances
   from the pinned shelf. Verify any useful first inward response
   in original-start FCEUX and retain any actual change that passes
   the joint 6843 gate for a separately bounded source and World 8
   continuation. Preserve simultaneous directions, controller 2
   and all original FM2 commands. Store raw evidence in
   `local/experiments/E390/`.

The single rebound must remain airborne through the shallow gap
sample. A west-bank reland followed by a new launch or a prior
horizontal reset is outside this comparison.

## Complete the remaining launch profiles

The first comparison matches the full rebound phase in both pinned
controls. It covers 245 dated profiles before the movement budget
stops the running 6765 launch with a three-update hold. None of the
covered profiles produces a first inward X448 correction. Preserve
the initial receipt and finish only the interrupted profile and
the later launch profiles.

Give the strongest possible first X448 correction X462.9375 and
an independent initial gap of 113.9375. Use the same E378 projection
on every date in the target window to find the latest date worth
pursuing. A dry player who has already started that jump can brake
by at most two raw units per update while remaining in air. A first
inward correction still needs nonpositive raw. Exclude positions
with raw speed too high to reach that sign by the last viable date.
Keep the original vertical and camera assumptions. Allow another
20 million represented moves and the original layer limit. No new
controller histories are needed unless the projected gate passes.

## Result

The vertical model matches **41** updates in the E378 and E379
power-on controls, including both ceiling bumps and their falling
fractions. The strongest starting X and camera gap can still
project to X564.3125 if the correction occurs on **6789**. On 6790
the same generous pair reaches only X561.8125. The necessary
latest first inward correction is therefore 6789.

The first pass completes 245 dated profiles in 14,999,777 movement
checks before stopping. The signed-speed follow-up completes the
remaining 78 in **3,158,314** checks with no limit reached. Across
all **323** profiles, no first X448 inward correction is admitted
by the applicable deadline. No controller trial qualifies. The
result covers an uninterrupted direct ceiling rebound from the
pinned upper shelf. It leaves new jumps after a bank reland and
routes already holding the camera outside scope.

[Initial evidence](evidence-first.json) · [Final evidence](evidence.json)

```sh
python3 -B experiments/E390-four-two-rebound-west-gap-contact/rebound_return.py initial \
  | diff -u experiments/E390-four-two-rebound-west-gap-contact/evidence-first.json -
python3 -B experiments/E390-four-two-rebound-west-gap-contact/rebound_return.py remainder \
  | diff -u experiments/E390-four-two-rebound-west-gap-contact/evidence.json -
```
