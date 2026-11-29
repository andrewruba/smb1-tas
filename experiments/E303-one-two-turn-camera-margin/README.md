# E303 · Bound the 1-2 turnaround from the full-speed middle landing

R000 enters the World 4 pipe on 3766 and reaches playable 4-1 on
3981. The previous interval requires the correct pipe by 3758
and would put playable 4-1 on 3960 with the observed loading.
E302 lands on the middle pipe at running speed on 3700 and survives
the Piranha Plant. Its 16 fixed turns do not begin early enough
to show whether a tighter turnaround can keep the early deadline.
E191's camera-close route shows that a separation of 124 can load
the warp while Mario is still standing on the pipe.

## Starting state and comparison

Start at 3700 in E302's pinned `delayed-middle-landing.fm2`, at
X2923.0625/Y128, raw/cache +40, camera X2793, normal control and
integer separation 130. The eastern middle-pipe support ends at
X2940.9375. Its left tile starts at X2912. The right pipe starts
at X2976 and its first possible right-foot top contact is X2964.
Check the loaded tiles in the pinned archive. Ordinary forward
scroll in this range adds the positive whole-pixel displacement.
Grant the right mapping as soon as Mario reaches X2816 plus the
candidate separation. This skips the parser delay and lets the
model turn even if the real mapping would arrive a frame later.

Run two finite horizontal relaxations from 3701 through 3718.
Allow up to two raw speed units of ordinary acceleration or
braking per update through the running cap of 40 in either
direction. At a possible grounded update also grant an immediate
signed clamp from running speed to walking speed 24 or a reset
from absolute raw speed below 11. The clamp and reset may include
another two-unit change on the same update. Credit no pre-mapping
displacements from side collisions, platforms or other objects.
The movement choice ignores facing, input-edge requirements, wall
and plant collisions, and whether the assumed vertical path can
exist. Both arms are optimistic in their movement choices.

- **Free support.** Allow ground-specific clamps and resets on
  every update, even in the gap between the middle and right pipes.
- **Support range.** Allow the same grounded rules anywhere at or
  west of the middle pipe's edge and at or east of the right pipe's
  first foot threshold. Also grant floor support anywhere from
  3717 onward. At ordinary top-of-pipe motion, Mario cannot cross
  the eastern supporting edge before 3708. The 48-pixel fall to
  the lower floor takes at least ten moves at five pixels apiece.
  Giving the first fall move on the departure update and allowing
  grounding on 3717 is deliberately favorable. Low routes under
  the pipe or external position writers are outside this argument.

For either arm, keep the farthest visited X for each exact X and
raw speed after the same update. Use sixteenth-pixel units. This
allows one pass to compare camera separations 124 through 130.
Other camera separations change only the modeled activation
threshold. They never set game RAM or count as playable states.
Keep at most 100,000 states per layer and evaluate at most eight
million movements per arm, recording any incomplete boundary.
Check the recorded E302 movement against both option sets through
3718 before trusting the numerical results.

For a mapped state on 3718, grant an immediate stop if still
heading east, then two raw units of westward acceleration per
update through 3758. Give at least one pixel of westward progress
per update without slowing that acceleration. This includes the
extra slack E302 used for possible slow terrain corrections.
Compare the best X against X2860.9375. Separately bound an ordinary
first mapping after 3718 by granting an immediate stop on 3719
at each activation threshold. Through 3758 there are 39 updates
and at most 77.25 pixels of progress under the same allowances.
At the closest threshold X2940 this still leaves X2862.75.

Keep the minimum helpful camera advance among modeled cases and
the position of the strongest real witness. This arithmetic uses
existing original-start evidence and no gameplay edits. A feasible
modeled case from the real separation earns a separately defined
controller attempt. Only an actual correct playable split, followed
by a calibrated full-run check from power-on, measures a time gain.
