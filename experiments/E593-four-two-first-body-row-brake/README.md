# E593 · Brake by sixteenths to land on the first lower source row

R000 is the displayed-axe reference. E589 recovers the
source pipe's Y128 lip on 7164 after a Y144 support on
7147. Its first deep contact is followed by an east
correction and a second stop. E071 has an earlier actual
body foot on 7145 at X1332.4375 from a slower cap line.
E398 excludes that measured origin on pace before
trying a changed original-start continuation. E512's
faster direct A18 descent passes into X1331.5625/Y140
on 7144, which touches the pipe with the right side
while both feet are still west. Bypass that side by
banking just enough earlier brake to keep X below 1331.
The next feet can reach the pipe's Y176 body row and
ground at Y144, retaining a running cache after the
new side stop. That is a different geometric recovery
from E589's earlier tall graft and two-row correction.

Stock small Mario samples sides at X+2 and X+13,
24 pixels below Y. The right foot uses X+12 and Y+32.
At Y140 the side can see the top pipe column `$10`
one pixel before the first effective body foothold.
At Y144 the foot snap happens before the side stop.
Fresh A on the next update reads this true support,
but the side mask still acts on the first horizontal step.

## Bounds

1. Authenticate the E512 native A18 tape and E071 body
   archive plus E589's original-start recovery. Confirm
   the verified stock movement and loaded tile rows.
   From E512's actual 7138 pose, compare all distinct
   airborne Left/Right/B effects independently through
   7145, with A released and opposition intact. Track
   first stop, camera and true supported Y144. Continue
   only through clear air until the first contact. Use
   at most 50,000 movements and 10,000 states per layer.
   Compare the best retained X and cache with the E071
   control and report how many lost sixteenths are needed
   before the 7144 side probe. Check E515's blocked-first-
   update horizontal and free vertical return bounds on
   the actual new states.
2. Use up to three distinct leading 7145 body phases,
   with preference for the strongest X then a different
   force or cache. First observe Right+B immediately
   from each control. Compare a fresh A1 or A2 on 7146
   with all eight horizontal and B masks. Use Right+B
   afterward through 7176. Allow at most 51 changed
   movies and 9,500 native advances, with the shared
   E512 control restored. Check body snap, blocked
   update, plant clearance, correctly held camera and
   first actual Y128 support. If the best route only
   improves this measured recovery, its first new
   Y128 support or first earlier body foot still earns
   one pinned FCEUX run from the original start.
3. A real mouth by 7160 needs actual Down, 47/0 through
   descent, World 8 by 7710, playable 8-1 by 7912 and
   calibrated displayed axe. Document measured local
   position and timing separately from the frame rule.

Preserve both controller ports, commands and opposite
directions. Use ignored `local/experiments/E593/` for bulk.

## Results

The exact movement comparison matches the six archived
E512 updates through the side stop and seven E071 updates
through the body foot. Its **1,773** new movement checks
leave 45 distinct clear poses on 7144. The next update
gives 49 distinct supported Y144 phases with a foot still
over the body after the side check. The strongest spends
exactly **10/16 pixel** by 7144 to reach X1330.9375 at
raw 39, one sixteenth before the side probe. It briefly
returns to raw 40 on 7145 before the foot and side checks.
The resulting X1332.4375 body matches the slower E071
position with camera X1210, one pixel farther west.

The three leading phases produce 51 native tapes in
9,152 advances, including the restored control. All 24
A1 variants reach clean Y128 on 7162 and all 24 A2
variants reach it on 7164. The three run controls yield
no safe shallow return. The blocked-update bound reaches
at most **X1346.5625 on 7160**, 23/16 pixel short of the
mouth even with favorable later movement. The shortest
free vertical return from these three measured caches
takes 17 updates and reaches Y128 on 7162.

The [original-start replay](candidates/early-body-return.fm2)
uses Left on 7139, neutral on 7140, Left on 7141–7142,
and Right on 7143–7145. It matches 39 native samples.
The body snaps to **Y144 at X1332.4375 on 7145** and the
side probe sets timer 16 and raw speed zero. Cache 40
survives the stop. Fresh Left+A on 7146 moves one
sixteenth west while rising to Y139, so the side probe
blocks Right without taking another westward correction.
Right+B then brings Mario back to **Y128 on
7162 at X1339.25**, raw 13, camera X1212 and 47/0.
This is two updates earlier and 14/16 pixel farther east
than E589's first shallow return. On 7160 the new movie
is still airborne at X1337.6875/Y122, **35/16 pixel**
ahead of E589 with the camera one pixel farther west.
No camera-safe mouth or earlier frame rule qualifies.

[Compact evidence](evidence.json) · [Native results](results.csv)

```sh
set -o pipefail
experiment=experiments/E593-four-two-first-body-row-brake
python3 -B "$experiment/first_body.py" | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/first_body.py" --csv | diff -u "$experiment/results.csv" -
```
