# E161 · Test the 8-4 underwater opening pipe's east side

R000 starts playable water at 16719, enters the
sideways exit on 17415, reaches final-room control on
17589 and touches the displayed axe on 17868. The
normal exit takes 174 updates to reach control and
resets the moving state. One earlier water exit is useful
if the complete original-start FCEUX replay also finishes
earlier and reaches the ending.

E032's movement screen matches R000 through the water
acceleration, leaving a 3/16-pixel gap to the exit probe at
X1075 on 17414. It excludes background contacts before
raw speed reaches 24. The first loaded pipe at X48–79
has its top at Y176. Small Mario can keep his left foot
there until integer X77. Once he leaves that edge and
falls to Y152 or below, his left side probe can still touch
the pipe if he returns to integer X77. With a nonpositive
horizontal speed, `ImpedePlayerMove` then adds a pixel
east and clears actual speed. The test asks when that
correction can occur and whether it gives any earlier
progress than the stock swim.

## Fixed edge screen

Take the exact R000 prefix through 16741, at
X66.6875/Y144, raw speed 16 and force 160. From the next
update use Right until the initial brake. Omit A or press
it for one update on 16742 or 16743. Start Left on
16747–16754, holding for 3–14 updates. Coast afterward
with neutral horizontal input, optionally add a new
four-update Left pulse on 16766 or 16772, and resume
Right on 16781. Preserve controller 2 and all original
movie commands. Run the 855 distinct histories through
16802 with automatic baseline and restored comparison,
at most 69,018 native updates. Observe the actual low
east departure and eastward correction. Verify a
representative new pipe contact in pinned FCEUX from
the original start.

```sh
python3 experiments/E161-eight-four-water-pipe-edge/edge.py --check
python3 experiments/E161-eight-four-water-pipe-edge/edge.py
```

Bulk output stays under ignored `local/experiments/E161/`.

## First-contact bound

Use the E032 noncolliding movement results and the
measured opening-pipe tiles to bound the first
potential forward correction before 16748. While either
foot contacts the top, normal downward motion cannot
skip the five eligible Y144–148 landing values.
The first fall on the east side requires X77, while the
E032 bound through 16748 gives only X75.8125. A west
fall requires X below 36 to put both feet west of the
pipe. Even granting raw 24 at once and a maximally fast
return from there, it stays behind R000 through 16748.
Check loaded terrain west of the pipe for any earlier
forward position writer and distinguish the noncolliding
bound from the actual tested side response.

From 16749 through 17414 R000 advances 1.5 pixels per
update. A forward side correction adds one pixel only
when Mario is stopped or moving west. It cannot add a
pixel to a capped forward step. A different object,
earlier room control, or special transition still needs
its own check.

## Compare the matching pipe in the final room

The water scout has a distinct pair of eastward corrections
just after it drops off the starting pipe. Check whether
the nearly identical opening geometry in the final dry
room can apply that pair before full speed.

Final control begins at X4152/Y144 on 17589. Its entrance
pipe covers X4144–4175 with top Y176. E108's ordinary
motion envelope is still west of the east departure at
X4173 on 17612. A first east departure on 17613 cannot
also reach the Y149 invalid-foot band. Before departure,
descending feet still on the pipe would align at Y144
through Y148. A last airborne sample above the surface is
at most Y143, followed by at most five pixels of downward
movement. This gives 17614 as the earliest candidate
update for a horizontal eastward correction at the pipe.

Both the rightmost pre-correction X4173.9375 and the +1
response are generous. The resulting X4174.9375 on
17614 has raw speed zero. Grant a full pixel on every
remaining update to 17621. Starting from zero, even
+2 raw acceleration units every update through that
window cannot exceed that displacement. The ordinary
left-wall clamp and first pipe westward route have a
separate bound. Check the relevant loaded columns,
state envelope, and cap frame against the saved data.
No new dry-room movie is introduced by this calculation.

## Verified outcome

All 855 inputs complete. There are 253 low east departures,
and 124 histories receive the eastward side correction. All
124 omit the first A stroke. The [selected corner route](candidates/east-corner.fm2)
coasts west at X77.125/Y149 on 16761. The descending
foot overlaps the pipe on 16762 and the invalid-foot
response leaves X77.9375/Y151 at speed zero. On the next
update the left side probe pushes Mario to X78.9375/Y152.
That is two one-pixel corrections in successive updates.
Pinned FCEUX matches all 48 full RAM samples from the
original start and confirms both corrected positions.

The water calculation puts a fastest hypothetical return
from the west at X58.4375 on 16748. No east departure is
yet in reach, leaving the previous X75.8125 ceiling on that
update. At the early side-pipe deadline this still gives only
X1074.8125, 3/16 pixel short. The verified corrections
occur after the stock swim is already capped.

In the final dry room the corresponding east correction
gives at most X4181.9375 on 17621. A west-side route gives
at most X4189.4375. R000 is at X4190.0625 on that update
and advances 2.5 pixels on each subsequent update through
the earlier axe check. Neither entrance-pipe correction
supplies the missing lead from the recorded room entry.

This closes the opening-pipe push for the two inspected
starts under their normal movement rules. No earlier exit
or complete finish is verified. [Compact evidence](evidence.json)

```sh
python3 experiments/E161-eight-four-water-pipe-edge/geometry.py
python3 experiments/E161-eight-four-water-pipe-edge/final_edge.py
python3 experiments/E161-eight-four-water-pipe-edge/catalog.py
```
