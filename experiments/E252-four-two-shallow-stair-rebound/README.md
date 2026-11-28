# E252 — Rebound from the deepest shallow 4-2 stair contact

R000 starts playable 8-1 on 7933 and finishes at 17,868. E122's
World 8 pipe on 7711 misses the previous lives-screen timer tick.
The target is a correct pipe entry by 7710 followed by an actual
playable 8-1 before 7933 and a calibrated original-start finish.

## Starting state and hypothesis

The ordinary route crosses the roof, runs off its right edge and
returns left to the World 8 pipe. Entering the chamber directly
through the left stair and roof junction could skip that detour.
Warp control 6 would still need to activate at camera X770 before
entering the World 8 pipe. The first search looks for a live route
through the junction at X784–838 and Y64–176.

Replay [E113's shallow contact](../E113-four-two-shallow-stair-apex/candidates/shallow-stair-contact.fm2)
from power-on. On 7554 Mario is X755.875/Y38 with raw and cached
speed 24 and facing both ways. The recorded sequence hits the side
on 7555, advances through four one-pixel foot corrections to
X760.25/Y47 on 7559, and lands at X759.25/Y48 on 7560. On that
grounded update raw speed is zero, cached speed is two and the
rightward input is masked. A fresh jump or a changed correction
before the landing may use the inner roof probe. A stable foothold
at X766 or beyond would define a new test for making it through.

In `DoFootCheck`, an invalid deep landing skips the side checks
and calls `ImpedePlayerMove` using the moving direction. A leftward
motion can therefore move Mario a pixel east during the shallow
Y37–47 part of a descent. The regular Y48 landing resumes the
side probes and can move him west. E101 adaptively searched the
shallower X758.125 path. E113 ended at 7563 after the initial hop
and did not search for a rebound from its farther-east states.

## Bounded input search

Run two 50-update searches after original rows 7554 and 7560.
Try every combination of A, B, Left and Right on each update.
Use the existing E099 native search worker with its chamber
ranking and width 256, with exact internal RAM deduplication and
the worker's normal three-per-bucket pruning. The maximum is
409,600 controller expansions across both searches, in addition
to their direct and restored controls. The worker settings and
fixed inputs preserve both directions, controller 2 and commands.

Check the archived starting poses against the tracked movie in
pinned NTSC and original-PPU FCEUX. Export the deepest live
shallow pose, best grounded support and any first chamber-side
pose. Replay the strongest changes from power-on in pinned FCEUX
to confirm physical state. Continue a verified chamber entry
through the actual warp and finish before claiming any gain.
Keep raw search data and trial exports in ignored
`local/experiments/E252/`.

## Verified results

The descent search completed **174,992** controller advances. Neutral
on 7555, Left on 7556, then three neutral updates reaches
[X760.3125/Y47 on 7559](candidates/descent-depth.fm2). This is
1/16 pixel farther east than E113 and 5.6875 pixels short of the
inner X766 probe. Right on the next update reaches the
[X759.375/Y48 foothold](candidates/descent-top.fm2), 1/8 pixel farther
east than E113's grounded state.

The search starting on the original 7560 foothold completed **184,880**
advances. Its best fresh jump uses Left+A and reaches X759.1875/Y44
on 7561 with raw speed −1. Its farthest changed grounded state also
reaches X759.1875. Neither search reached X766 or entered the chamber.

Pinned FCEUX from power-on confirms the two improved contacts and the
two best changes from the earlier grounded witness. Each replay
matches all 2,048 RAM bytes of its archived starting state and agrees
with the native search at the selected checkpoint. The search uses
width and bucket limits. These inputs improve the shallow contact
slightly without reaching a World 8 pipe or timing comparison.
[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
export QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy
python3 -B experiments/E252-four-two-shallow-stair-rebound/rebound.py check
python3 -B experiments/E252-four-two-shallow-stair-rebound/rebound.py run
python3 -B experiments/E252-four-two-shallow-stair-rebound/rebound.py verify
python3 -B experiments/E252-four-two-shallow-stair-rebound/rebound.py report \
  | diff -u experiments/E252-four-two-shallow-stair-rebound/evidence.json -
```
