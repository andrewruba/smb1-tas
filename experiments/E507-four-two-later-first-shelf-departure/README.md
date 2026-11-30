# E507 · Move the first-shelf departure by one or two updates

R000 is the full-run reference. E500 carries X1108.875 on
7055 at raw 40 and camera gap 123 over the lift. Its fixed
no-A departure on 6929 reaches the second-strip side at Y132
on 6938. Delaying the exit while retaining running speed
could bring the first side correction at Y124 or Y128 and
change the repeated correction on the next update.

E489 varies several short preparations after the 6926 shelf
landing and compares contiguous A holds. E500 closes the fixed
6929 no-A drop using the measured first support. E473's earlier
upper-corridor route and E431's lower-to-upper route reach
different supports and bound ordinary west returns from those
supports. Here the input branch starts just before E487's actual
6926 shelf landing, then gives the delayed shelf a different
first contact and an optional fresh A while actually supported.

## Bounds

1. Authenticate E487's native A3 leftmost head-bump trace and
   its candidate movie. Match its preselected branch on 6922
   to the original-start E500 movie prefix, and match overlapping
   FCEUX observations after 6926 on the unchanged input. Check
   the loaded X816 and X864 Y144 tiles, empty foot row at Y160,
   stock `X_Physics`, `DoPlayerSideCheck`, `ImpedePlayerMove`
   and `ScrollHandler`. The fixed horizontal model uses the
   left-foot departure threshold X829, the right-side threshold
   X851, and the verified dry vertical samples shifted by the
   departure date. Verify that model on the original archive.
2. From the measured 6922 state, compare all distinct ordinary
   non-A movement classes through a fixed departure on 6930
   or 6931. Use the actual 6926 support and unmutated loaded
   terrain. Model cap-feasible arrivals at the west side with
   Y at least 120 and less than 136 on or before 6940. Preserve
   direction, facing and force through the first modeled stop.
   Prune insufficient X only against the explicit raw-40 cap.
   Allow four million movement advances and 140,000 states per
   layer. A camera X738–745 stop at an on-pace X earns a native
   comparison. Take up to six distinct models per stop date,
   preferring greater post-stop X and favorable facing.
3. Replay those approaches through 6982, using one of four
   restart prefixes beginning on the update after the new stop.
   Use B then Left+Right+B, Left+B then Right+B, B then
   Right+B, or continuous Right+B. Adapt the already verified
   four grounded Left+Right+B updates to the actual predicted
   lower-floor date. Also compare at most two model prefixes
   that retain supported Y112 through 6929 or 6930. From each
   actual retained shelf try A2, A5 or A9 with Right+B or
   Left+Right+B on the launch update, and A10 with a single
   early release on its third or fifth update. Restore the
   unchanged controller and compare the native first side stop,
   shelf and floor dates, peak held camera gap and bridge cap.
   Allow at most 88 changed movies and 12,400 native moves.
4. A live bridge at least as far east as E500 with one new
   camera pixel, or a new fraction east with gap at least 123,
   qualifies for a lift continuation. Keep up to two distinct
   candidates and compare at most six lift jumps or lift and
   vine continuations per candidate through 7059. Allow 9,000
   further native advances and one original-start FCEUX pin.
   Source 47/0 by 7160, World 8 by 7710, playable 8-1 by 7912
   and original-start axe timing earn separate verification.

Preserve normal controller playback, both ports, opposing directions
and command rows. Keep bulk output under ignored `local/experiments/E507/`.

### Bound the recovery after the delayed dry contact

After the first dry west stop, grant initial force 255, one
blocked Right update, maximum doubled friction 456 for the
first positive airborne update and every grounded update, and
416 on the intervening airborne updates with raw cache below
25. Both observed contact dates place the next position too
far west of the side threshold or too low for a repeat. Compare
the maximum held X against the camera column before testing
pace. Separately take all modeled 6939 Y132 contact phases
through the measured B-only, Left+Right+B, then running air
restart and E496's exact dry floor model through 6972. Allow
30 million movement checks and 250,000 states per layer.
This second comparison varies the ground motion after the
named restart. Other slide or jump strategies remain outside it.

## Results

The opening model completes 639,001 advances and retains
8,025 distinct first-contact states. The 6930 departure can
hit the second-strip side on 6938 at Y128, four pixels higher
than E500's stop. Its farthest contact stops at X850.4375 with
camera X739. The 6931 departure has no cap-feasible side stop
by 6940 under the stated bounds.

The native batch completes 64 changed histories and 10,882
advances. All 48 dry cases match their predicted first-stop
date, X, Y, camera and force. The 16 fresh A trials start from
the measured later shelf supports. Fourteen land on the second
strip top, and two get a first stop on 6969. The best capped
bridge with gap 123 is **X925.0625 on 6982**, 21/16 pixel west
of E500. It starts with the 6939 stop at X851.9375/Y132 and
camera X740, then reaches X863.1875 on the last held update.

The favorable dry-recovery calculation grants 181/16 pixels
of movement before camera release. It bounds the held gap at
122.75 after a 6938 stop and 123.25 after a 6939 stop. Allowing
all grounded controls after the measured air restart checks
4,623 distinct projected floor states in 22,108,215 moves.
The fastest capped gap-123 result is X900.0625 on 6972 and
projects the same X925.0625 on 6982. The bridge condition
did not qualify for a new shore or source replay.

[Compact evidence](evidence.json) · [Result rows](results.csv)

The comparison uses the ignored E487 `braked-running` replay
and the E500 `fceux-gap123` original-start trace.

```sh
set -o pipefail
experiment=experiments/E507-four-two-later-first-shelf-departure
python3 -B "$experiment/delayed.py" | diff -u "$experiment/evidence.json" -
```
