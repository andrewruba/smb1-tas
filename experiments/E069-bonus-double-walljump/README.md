# E069 — Test the 1-1 bonus-room double walljump route

## Hypothesis and objective

Parent R000 reaches the 1-1 underground bonus room at 655, enters its exit at
766, returns to the surface at 1048 and starts playable 1-2 at 2486. The
[E047 flag-ending audit](../E047-flag-moving-direction/plan.md) measures
an earlier same-path interval gate at 1816, one frame before R000 sets the
timer. A gain must survive both the surface continuation and the ending. Use
actual 1-2 control with an original-start full-run check for any promotion.

[Asumeh's minimum-contact submission #9437S](https://tasvideos.org/9437S)
describes a route using two left-wall jumps instead of R000's first jump from
the floor and second jump from the coin ledge. The two wall contacts may allow
a higher release with speed left to accelerate across the room. The author
also brakes at the sideways exit to avoid a collision while collecting as
few coins as possible. Separate the changed launch from that category-specific
constraint and measure both the downstream pipe and the 1-2 boundary.

In the measured bonus room, the wall is X0–15. Its right face can interact
with the left foot before the ordinary floor at Y208. The next raised floor
is X64–175 at Y160. Both routes must reach the sideways pipe near X208. The
relevant source is `L_UndergroundArea3`, `PlayerBGCollision`, `LandPlyr`,
`ImpedePlayerMove`, `CheckForJumping`, `SideExitPipeEntry` and
`DisplayIntermediate`. [E028](../E028-transition-discovery/BONUS_ROOM.md)
varied the falling entrance and first ledge jump but used the inherited
suffix after 706. An actual successive walljump is a separate launch.

## Fixed observations

Exactly two original-start replays through 2650, one unchanged official
Asumeh input movie and one unchanged R000 control, each with a 180-second
wall limit. Use the shared pinned FCEUX 2.8.0, NTSC, original PPU and PRG0
ROM. Reuse the unchanged E028 original-start observer, with RAM snapshots
and read-only instruction rows from frames 540–2650. Both movies run from
their own power-on and preserve all controller bits, reset commands and
port settings. There are zero changed inputs in this phase. Retain full
local observations under ignored `local/experiments/E069/`.

The observed first 1-1 control and first bonus control distinguish startup
and pre-bonus differences from the launch itself. Compare first wall or floor
support, fresh jump, sustained travel above the ledge, pipe entry, surface
control, and playable 1-2 both in absolute frames and elapsed from the room
start. An earlier local result or a source-backed alternative contact can
justify a separately defined bounded input trial. The original-start
observer is used here because there are no branches and the decisive
wall contacts require instruction observation.

```sh
python3 experiments/E069-bonus-double-walljump/observe.py --check
python3 experiments/E069-bonus-double-walljump/observe.py donor
python3 experiments/E069-bonus-double-walljump/observe.py baseline
```

Retrieve the existing donor with the official submission's Download button.
The archive and its exact sole FM2 member stay in ignored `local/reference/`.
Their SHA256 pins and those of the observer, source and control are recorded
in `definition.json`. A record gain is unmeasured at definition time.
