# E094 — Short-hop from the last part of the 4-2 warp-room roof

The E017 retimed movie enters the World 8 pipe on 7714 and starts
playable 8-1 on 7933. Entry by 7710 may reach the previous boundary
on 7912. The actual playable split and displayed finish are the
timing measures.

E078 tested short roof jumps on 7604–7617. Its earliest leftward
clearance occurred on 7642 at X958.4375/Y57 with raw speed −1.
It landed on the right-hand pipe on 7660, too far east to reach
the required pipe in time. The E017 retimed comparison first clears
below the side probe at X957.5625/Y56 with raw speed −7 on 7644.
On the last part of the roof, moving left before reaching Y56
can still strike the side at integer X957. A later short jump may
reach that corner either with more negative speed or with prior
downward motion. Use the known E078 inputs for comparison and test
the late jumps separately.

## Fixed late takeoffs

Replay the exact original-start E017 `coast-nine-frame-retimed.fm2`
through 7616. Mario is at X927.0625/Y32 at raw speed 40, and the
World 8 warp is active. Use Right+B on the roof and launch on each
of 7618–7628, holding A for one, two, or three updates. Independently
use Right+B, Left+B, or Left+Right on the update before takeoff.
Start Left+B on the takeoff update or after 1–16 updates, preserving
A during the chosen hold. Before that brake, use A alone or neutral
according to the hold. Keep Left+B through 7670. Preserve the
second controller and original movie commands.

The verified `PlayerBGCollision` side test samples X+2 and Y+24
on the west side. `JumpSwimSub` selects falling gravity after
releasing A and `ImposeFriction` uses the facing from before the
launch. Record the first descending pose below the roof with
leftward speed, the first right-pipe landing, and any lower support.
Track both X and the signed raw speed on every update around the
corner. For ordinary motion, a potential continuation must satisfy
`X - 2.5 * (7710 - frame) <= 812.9375` at its next useful support.
Even a state that passes this optimistic bound still needs the real
World 8 latch and playable 8-1. A candidate that crosses the frame
rule will receive a full original-start pinned FCEUX verification.

The 1,683 changed histories are split into three 561-entry batches,
each with a direct parent and restoration control. The combined
ceiling is 114,054 emulator updates. Full observations and unselected
movies are local-only under `local/experiments/E094/`.

```sh
python3 experiments/E094-four-two-late-roof-hop/late_hop.py --check
for prep in run left both; do
  python3 experiments/E094-four-two-late-roof-hop/late_hop.py "$prep"
done
```

## Follow-up from the measured late hops

The late jumps record 299 leftward clearances, 533 right-pipe
landings, and five lower supports. The earliest changed leftward
clearance is on 7644 at X957.875/Y57, raw −3. The best changed
support for the timing bound is that route's X945.75/Y128 landing
on 7662. It is still 12.8125 pixels short on 7710 under immediate
full left speed. Leave the late-jump family at its measured bounds.

Try a run-off with different stored acceleration. In verified
`ImposeFriction`, while moving right on the dry roof at raw 40,
Right+B adds 228 to the fractional byte and clamps at 40. With
B alone, the observed ground scheme subtracts 208 instead. The
subtraction does not borrow from the raw speed if the old byte
is at least 208. This gives another way to set the force without
paying for an earlier jump or reducing the predicted capped X.
The two update choices are a source model until checked in replay.

Replay the same E017 movie through 7598, X882.0625/Y32/raw40 and
force72. Before each initial Left+Right brake on 7621–7628,
enumerate reachable force values using the two capped input
choices. Use one representative per force value per brake.
After the brake, coast until Left starts five through ten updates
later. Separately insert no second Left+Right pulse or one on
7631, 7633, or 7635. Keep Left through 7670 and preserve other
movie rows and commands. Deduplicate identical input histories.
The early and late batches contain 804 and 892 changed histories,
bounded by 137,596 native updates with their parent controls.

Compare the predicted pre-brake phase and X, first below-roof
clearance, right-pipe support, and lower support. Apply the same
7710 position gate before selecting any warp continuation.

```sh
python3 experiments/E094-four-two-late-roof-hop/no_hop.py early
python3 experiments/E094-four-two-late-roof-hop/no_hop.py late
```

## Verified run-off result

All 1,696 changed run-offs match the predicted capped position and
force at the update before their first Left+Right brake. The best
return begins its fall on 7633 and clears the roof on 7643 at
X958.4375/Y56 and raw −5. It lands on the right pipe on 7661 at
X937.75/Y128 and raw −24. The E017 parent lands on 7662 at
X935.5625 with the same raw speed. Granting the changed landing
immediate full leftward speed puts Mario at X815.25 on 7710,
2.3125 pixels short of the rightmost acceptable pipe position.
No changed support qualifies for the World 8 continuation.

Pinned FCEUX replays the [selected drop](candidates/roof-drop.fm2)
from power-on and matches all 364 native comparison values.
The replay stops on 7670. The first launch with the minimal Qt
backend timed out before recording the window. The rerun used
the offscreen backend. [Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E017-acceleration-physics/physics/trace.py \
  --movie experiments/E094-four-two-late-roof-hop/candidates/roof-drop.fm2 \
  --out local/experiments/E094/fceux-drop-002 --start 7610 --end 7670
python3 experiments/E094-four-two-late-roof-hop/catalog.py
```
