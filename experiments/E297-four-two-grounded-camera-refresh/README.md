# E297 · Refresh the 4-2 camera hold from the positive-speed floor

E294 reaches X564.0 with raw speed 40 on 6843. The early source
approach requires X564.125 and at least 132 integer pixels of
camera separation. E294 ends with separation 129. A correct source
latch by 7160 must preserve destination 47/0 through descent.
The playable 8-1 split and calibrated displayed axe measure the
potential win against R000's 7933 and 17,868.

## Starting state and hypothesis

Use E294's retained `recovery.fm2` from power-on. At 6796 it has
grounded X478.4375/Y128, camera X361, raw/cache +1, force 184,
left facing and right movement, and collision timer 15. Its
fast jump releases the side check on 6799. At 6810 it reaches
X490.125/Y107 at raw 24 and retains camera X361 with timer 1.
The camera moves to 362, then 364 on 6811–6812, fixing the
129-pixel separation. The slower phase-three parent holds
camera X361 through 6813. Both anchors come from pinned FCEUX.

The verified code calls `GetPlayerAnimSpeed` before updating
the grounded facing direction. A B-only or Left+B row can
zero a positive raw speed below the skid threshold when
direction and movement differ. At Y128, a solid left probe
can then apply a one-pixel right correction and refresh the
side timer. A fresh jump after this correction may benefit
from that held camera time. The ordinary flying path above
the shelf has no solid side probe when its timer expires.
E294 tests uniform neutral, Right+B, or Left+Right+B preparation
through the first launch on 6797–6799. Here the deliberate
skid is inserted after independent forward preparation, and
the first launch can be as late as 6802.

## Bounded grounded reset and first launch

Branch after 6796. Use Right+B or Left+Right+B before a reset
on 6797, 6798, 6799 or 6800. On that reset row compare B only
or Left+B. Try a fresh jump one or two updates later, using
neutral or Left+Right+B on any intervening update. Vary all
four horizontal masks on the fresh A, with B pressed, and
hold A for one, two, or three updates. Use Right+B on other
updates through 6843. As a comparison, try uniform Right+B
and Left+Right+B preparations followed by fresh A on 6799–6802,
with the same holds and launch masks but no deliberate reset.
Keep controller 2 and commands intact. Deduplicate schedules,
keep the inherited E294 route as the direct and restored
control, and cap at 816 schedules and 46,000 native advances.

Compare actual resets, raw and cached speed at the first launch,
last held camera frame and the first open Y112 shelf support.
Use the E200 ordinary-motion calculation from each distinct
open support whose generous pace and camera bounds could reach
X564.125 with separation 132. Cap the model at two million
advances. Independently replay the strongest distinct supported
state from power-on in pinned FCEUX. If a state can meet the
pace and camera screens, retain up to four such histories for a
separately defined second-hop and source-pipe trial. Keep raw
traces and unselected exports under local/experiments/E297/.
