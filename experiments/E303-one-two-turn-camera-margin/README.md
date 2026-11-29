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

## Result

The saved original-start FCEUX trace confirms the two pipe tops,
the empty space between them above Y208, and the positive whole-pixel
scroll on all updates before mapping. All 18 observed horizontal
updates fit both movement arms. The models complete **796,772** free
support and **659,630** support-range advances. Their maximum layer
widths are 22,512 and 20,690 states, respectively.

| Integer camera separation | Best deadline X with support range | Clearance to the pipe |
| ---: | ---: | ---: |
| 130, measured | 2862.8750 | 1.9375 px short |
| 129 | 2861.8750 | 0.9375 px short |
| 128 | 2860.8750 | 0.0625 px available |
| 127 | 2859.8750 | 1.0625 px available |
| 126 | 2858.8750 | 2.0625 px available |
| 125 | 2852.9375 | 8.0000 px available |
| 124 | 2846.2500 | 14.6875 px available |

Free support would let the exact separation-130 start reach
X2859.0 by the deadline. It uses a grounded reset on 3715 at
X2946 in the physical gap. Even the support-range result at 128
uses the granted early floor reset on 3717. Thus the exact E302
start needs **at least two camera pixels of help** if Mario keeps
the same X and speed on 3700 and the setup uses only ordinary
movement. The two-pixel case gives one sixteenth of a pixel of
margin in an optimistic model. Separation 124 keeps the trigger
within actual middle-pipe support and is a stronger target for a
controller prefix. A different landing or camera displacement
needs its own game evidence.

No controller trials or timing claims follow from these bounds.
[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E303-one-two-turn-camera-margin/margin.py check
python3 -B experiments/E303-one-two-turn-camera-margin/margin.py report \
  | diff -u experiments/E303-one-two-turn-camera-margin/evidence.json -
```

## Follow-up · Earliest fall to the floor between the pipes

The initial support-range result grants ground in the gap on 3717.
Before choosing return inputs from a camera-closer landing, check
whether that support can occur at all by 3718. Keep the same pinned
starting body position, speed and floor at Y128. Check the loaded
columns and tile rows the head can reach in the first nine
updates. A dry jump starts at vertical
speed −4 or −5 and resets both fractional movement bytes. Grant
the less upward jump and a full raw vertical unit of acceleration
on each subsequent update. Its first nine displacement updates are
bounded by −4 through +4, so it cannot get below Y128 before 3710.
The earliest ordinary east departure is 3708. An ordinary walk-off
does not advance Y while the grounded horizontal dispatch runs.
Both kinds of early east departure therefore leave Mario no lower
than Y128 on their departure update. A west-side departure cannot
cross from the west pipe-foot limit to the east gap in time.

Reaching Y176 for grounded input by 3718 requires Y176 at the end
of 3717. Even five pixels per update after the earliest departure
only reach Y173. Repeat the existing support-range calculation
with no floor grounding in the gap through 3718. Continue to grant
any support at the pipe edges, favorable movement after 3718, and
instant warp mapping at the modeled threshold. Compare the camera
target to the original favorable bound. This extension adds one
arm within the original per-arm ceilings and zero emulator trials.

The reachable head probes stay in the X2896–2959 tile columns
and Y96–144 rows during the early window. All these tiles are empty
in the pinned start. The upper ceiling at Y32 is outside this
height range. The hypothetical west departure would first reach
the east gap on 3727 even at uninterrupted cap in both directions.

The tighter arm completes **604,994** advances. At the measured
separation of 130 it misses by **5.3125 pixels**. At 128 it still
misses by **2.5 pixels**. Separation 127 misses by **11/16 pixel**,
and separation 126 is the widest tested case with modeled margin,
**1.1875 pixels**, after granting the favorable return. A matching
ordinary landing needs at least four camera pixels from E302 under
this geometry. Reaching that target is a prerequisite for an
actual turnaround and correct early pipe test.
