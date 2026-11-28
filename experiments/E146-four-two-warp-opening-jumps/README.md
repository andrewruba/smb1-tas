# E146 · Search the real jump and landing order at the 4-2 warp entrance

E122 starts playable in the warp room at 7236. It reaches
X62.0625 at raw 40 on 7268 and carries that speed to the roof.
Its World 8 pipe latch on 7711 is one update after the earlier
gate. A usable lead in the warp-room opening might change
which update clears the roof edge.

E123 varied fixed ground preparations and the jump beyond the
first gap. It did not find an earlier running prefix. E108's
horizontal relaxation can permit an impossible ground update
in the middle of the first jump. This search uses the actual
landing order. A may be pressed or released on each update.
A new jump requires grounded state and a new A press. The
cached horizontal speed selects the vertical start and gravity
from the verified game. The horizontal step uses the E108
model, with Down filtering and both opposite directions.

Use the pinned E122 observation from 7236 through 7268. At
7236 the initial X is 24, Y176 and horizontal speed, force and
cache are zero. The first gap occupies X64–79. Before the
terminal update, even E108's corresponding relaxed bound is
at most X60.8125, so the left foot remains on the entrance
floor for a grounded pose. At the terminal step check both
feet explicitly. No different wall, item, or enemy movement
is modeled in this opening window.

Check every parent update against the original-start FCEUX
trace. Test independent horizontal and A choices until 7268,
staying at X16 or farther east to leave the screen-edge clamp
outside the model.
For the same movement and vertical state at a frame, keep the
furthest-right X. Prune only if at most two extra raw units per
update up to the appropriate cap cannot match X62.0625.
Allow no more than one million states per frame and 40 million
transitions. If the bound is hit, record incomplete coverage.

Replay up to 16 leading or tied distinct physical poses in the
native harness. A new positive lead earns a later gap and roof
continuation, then an actual World 8 pipe and 8-1 timing check
before any full-run claim. Preserve the original movie commands
and second controller. Store raw observations in ignored
`local/experiments/E146/`.

```sh
python3 experiments/E146-four-two-warp-opening-jumps/opening.py screen
python3 experiments/E146-four-two-warp-opening-jumps/opening.py replay
```

## First-gap result and fixed continuation

The search matches 32 parent updates and evaluates 31,381
transitions. Eight terminal states tie X62.0625 on 7268.
All eight match their modeled movement and vertical tuples
in native replay. There is no positive position lead through
the cap checkpoint.

The first-ranked short second jump reaches the far floor at
X94.5625/Y176 and raw 40 on 7281 in pinned FCEUX. That is
13 frames earlier than E123's earliest changed far floor.
It matches E122's X on that update. With inherited neutral
inputs it then slows on the floor. The original-start
observation matches all 33 overlapping native RAM samples.

Keep that exact prefix through 7268. Use Right+B through
7300 and resume the original E122 inputs on 7301. This is
one fixed continuation. It preserves full-speed running
on the earlier floor while potentially changing the stored
force before the roof. Measure its actual pipe latch, 8-1
start and calibrated finish independently from power-on.

```sh
python3 experiments/E146-four-two-warp-opening-jumps/continue_gap.py
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 scripts/measure_timing.py --limit 19000 \
  --movie local/experiments/E146/short-run.fm2 --out local/experiments/E146/timing-short-run-001
```

The held-Right run preserves X142.0625/Y176 and raw 40 on
7300. Its force 88 and facing right differ from E122's 96 and
facing left. The later B-only coast loses one raw speed unit
and the unchanged climb inputs miss the roof.

Keep the same early landing. Substitute B alone on 7269–7280
and on 7283 and preserve all other rows of that continuation.
This gives force 68 on 7300 with the right facing and running
timer 10. The first rightward ground advance at 7319 should
then match E122's carried force even though the earlier
facings differ. Check the climb, World 8 split and actual
displayed finish in pinned FCEUX.

```sh
python3 experiments/E146-four-two-warp-opening-jumps/continue_gap.py --match-force
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 scripts/measure_timing.py --limit 19000 \
  --movie local/experiments/E146/short-run-matched.fm2 --out local/experiments/E146/timing-short-matched-001
```

## Verified timing

The [force-matched replay](candidates/short-gap-tie.fm2)
lands on 7281 at full speed and continues at X142.0625/Y176
on 7300 with force 68. The 7319 rightward update leaves force
40, and by 7326 the route matches E122's X, Y, speed and force.
Pinned FCEUX 2.8.0 measures the World 8 pipe on 7711 and
playable 8-1 on 7933. The axe handler runs on 17867, the
displayed endpoint is **17,868**, and the ending check passes
on 18757. The three axe-neighborhood images match the pinned
E122 comparison byte for byte. [Evidence](evidence.json)
pins the diagnostic and both longer replays.

## Left-edge opening bound

The original screen excluded X below 16. The saved E122 warp-room
replay shows that its first four columns are empty above the flat floor
on 7236 and all enemy slots are inactive. The verified room enemy
stream is the lone terminator under `E_GroundArea16`. The ordinary
movement cap is raw 40, and horizontal acceleration is at most two raw
units per update. The left screen clamp in `KeepOnscr` sets integer X
to the camera's left edge at zero and can clear speed.

Grant the retreat its first clamp as soon as X drops below 16, even
though the actual clamp can require a farther retreat. With X24 and
raw speed zero on 7236, ten maximum leftward steps reach only X17.125.
The first eligible update is 7247. Grant X16.9375 and a free speed
reset on that update. Twenty-one maximum rightward steps, capped at
raw 40, add 28.75 pixels and reach at most X45.6875 on 7268. The
observed ordinary opening is already at X62.0625 and then moves
2.5 pixels per update to warp activation at X882.0625 on 7596.

The saved game frame counter also increments on all 474 updates from
7236 through 7710, including the warp-text activation. These checks
use the existing E122 original-start trace with SHA-256
`def79bd2360e3f03c8af84ffdbe19600819af1035c67159ad5059e8915f312e1`.
The bound applies to an initial retreat toward the fixed left camera
edge under ordinary movement. No changed controller inputs were run.
