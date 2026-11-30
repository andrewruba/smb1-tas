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
