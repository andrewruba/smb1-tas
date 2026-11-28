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
trace. Test independent horizontal and A choices until 7268.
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
