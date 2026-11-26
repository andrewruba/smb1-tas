# E042 earlier-launch arm — definition before execution

Eight fixed histories, from the same full E017 parent, branch after6758 through
6843. The eight entries were committed at `2dd3b9d` and have completed. This arm changes the early jump/contact
phase after the nine-entry force pilot; it is separate from the ledge repair.
Root reviews and commits these files before GO. Bounds are in [plan.json](plan.json).

The pilot measured k6's first speed-reset side contact on6787, Y121, after X
would have reached467.4375. Its small-player upper side probe reaches the brick
row at Y+8=129. Holding the existing6774 jump longer cannot clear that frame:
holds12–14 predict Y120 and probe128, still in the brick row. No hold-only trials
were allocated. Position integration precedes the gravity update, so a later
button release cannot recover another pixel on that frame.

Instead, k5/k6 have force216/244 before6772. Left on6772 uses208 without a borrow,
retaining raw40 and setting facing2. A direction-neutral fresh jump6773 then
uses the same high-speed vertical category. Move the two initial neutral-direction
jump frames and the eight-frame Left train one frame earlier. Source integration
predicts Y119/118/117 on6787 for holds11/12/13, clearing the upper side probe.
This is a hypothesis about the changed inputs, not an observed outcome.

For each of k5 and k6, include its unchanged launch control and three earlier
launches. The exact changed launch is Left+B6772; direction-neutral B+A6773–6774;
Left+B+A6775–6782; Right from6783; and A held11/12/13 frames from6773. More
precisely, only L/R/A bits are replaced on6772–6785, preserving B and all other
bits on each original row. The original Right removal for k5/k6 remains on
6759–6763/6764. All other rows remain unchanged, including Left6791–6792,
exit jump6799, later recovery, original-start prefix, commands, controller2,
headers and the entire suffix. Opposite directions are preserved.

The two controls must be byte-identical to the completed pilot's k5/k6 movies.
There are eight explicit histories, six changed launches, two automatic harness
controls and two automatic observer controls. The unchanged E026 Lua observer
replays the exact completed job. It checks255 saved control samples across51
fields (baseline k0, k5 and k6 for6759–6843), all nine full terminal RAM pairs,
full native-state restoration and the repeated baseline. It creates no new
inputs or longer horizon.

The primary gate is no early speed-reset side contact on6787, followed by actual
first head/foot contact and grounded geometry. Hold11 predicts first nonnegative
vertical speed6789/Y118; hold12 predicts6790/Y116; hold13 predicts6791/Y113, where
the foot-nibble landing branch could create a distinct Y112 foothold. Later
collisions may invalidate these free-flight predictions. Observe them rather
than assuming the old tap or exit remains appropriate. Retain a useful changed
state even if those inherited inputs fail; any tap/exit/recovery repair requires
a separately committed finite definition.

At6843 compare X, camera separation, signed speed and viable geometry against
E017 X558.9375, camera426, separation132.9375, speed40, groundedY112. Preserve
strict fractional Pareto improvements and distinguish different contact/height
states. No next-section or full-run gain is claimed at this horizon. Any eventual
route must preserve correct warp entry through loading, beat playable8-1 at7933,
and undergo original-start FCEUX and calibrated finish verification.

Relevant verified `prg.asm` branches: jump/friction4910–5048, ground/air movement
4735–4802, force5091–5135, gravity6664–6700, foot/side checks11180–11281. Required
workflow/scoring/toolchain/source documents were read for this research. This
early contact arm does not resume the parked late-roof investigation.

```sh
python3 experiments/E042-top-clip-force-phase/height/generate.py
python3 experiments/E042-top-clip-force-phase/height/check_definition.py
# Only after root commits the frozen definition and gives GO:
python3 scripts/try_inputs.py --movie experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2 --config experiments/E042-top-clip-force-phase/height/config.json --out local/experiments/E042/height-001 --timeout 180
python3 experiments/E042-top-clip-force-phase/height/observe.py --run local/experiments/E042/height-001 --out local/experiments/E042/height-observed-001
```

Root owns git, global progress and FCEUX. This arm stays within `height/`; the
other author owns E042's top-level catalog and ledge repair.

## Result: earlier overhead interruption

All eight entries and exact observations completed; all13005 historical control
values and nine full terminal RAM pairs match. The six changed launches confirm
raw40 after the earlier prep, but their rise is interrupted on6780 at Y140:
k5 is X454.25 and k6 is X454.3125. Vertical speed becomes0 while A remains held.
The inherited launch reaches Y140 one frame later at X456.3125. This is consistent
with an earlier overhead head contact; no new instruction-hook replay was run
for this height arm.

That interruption invalidates the free-flight prediction before the intended
side-clearance gate. All six then reset horizontal speed on6787 at Y153 and
ground on6793 at Y176. Within each force phase, holds11/12/13 end with identical
full RAM. No new useful foothold or upper passage survives. The best changed
endpoint is k6 at X466.4375, camera355, separation111.4375, speed2 and groundedY176.
No section or run timing gain was established.

`catalog.py` checks all eight exact movies, the historical definition pins, saved
control values and terminal snapshots. `evidence/summary.json`, `screening.csv`
and `selected-checkpoints.csv` retain this bounded native negative. Use the
definition checkout at `2dd3b9d` for its original frozen checker; the current
catalog handles the later README/results update.

A separate delayed-braking definition may test the precise earlier overhead
alignment. It is not included in these eight entries or their result. No wider
hold, delay, exit or recovery search was executed here.


## Later probe-coordinate correction

The direct-recovery full-RAM/source audit establishes the small-Mario collision
row: head `(X+8,Y+18)`, feet `(X+3,Y+32)` and `(X+12,Y+32)`, and both left/right
side samples at `Y+24` (X+2 andX+13). Small Mario selects adder offset14 in
`prg.asm`11132–11143 and12295–12308. Earlier explanatory references to an upper
side probe atY+8 used the wrong size row. The measured clearance gateY<=119
remains correct because the actual top blocks begin atY144:119+24=143.
The head and side outcomes, player coordinates, exact input definitions and
FCEUX hook observations remain unchanged. Frozen prediction files are preserved;
this note corrects their interpretation explicitly.
