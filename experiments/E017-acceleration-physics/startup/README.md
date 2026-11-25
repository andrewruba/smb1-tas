# E017 startup acceleration state

Parent R000; E017 plan committed at `3444afa`. This arm changes only controller
inputs. Shared harness, emulator and ROM are unchanged. Allocation: at most
9,000 explicit entries, counting configured controls and repeated horizons.

## Source hypotheses

The relevant byte-verified `prg.asm` paths are `PlayerCtrlRoutine` (4357),
`OnGroundStateSub` (4735), `X_Physics` (4991), `GetPlayerAnimSpeed` (5055), and
`ImposeFriction` (5091). Physics chooses speed caps and friction using the prior
facing/moving state. Facing unequal to moving doubles friction. The grounded
animation/skid routine then reads raw saved controller bits, before facing is
updated from the effective horizontal bits. Holding Down plus a horizontal
button clears effective horizontal/vertical bits on the ground, while those
raw saved bits remain available to the skid routine. This split is a concrete
input-driven opportunity to preserve facing or manipulate fractional force.

Airborne low-speed motion uses a walking cap regardless of B. Stored absolute
speed at least 25 selects the running cap in air. Grounded B only refreshes the
running timer when effective horizontal bits equal moving direction. A fresh
jump can therefore prevent or preserve the next frame's speed-cap choice,
depending on the exact landing state.

E004 varied a fixed neutral / Right+B / Left boost sequence and excluded Down
or fresh landing jumps. E015's 8-2 heuristic startup beam used horizontal/A/B
inputs without Down; it was not an exhaustive proof. These new finite families
must be judged on complete states, not treated as reruns of that fixed pattern.

## First family, defined before execution

R000's final-room hop lands after 17611, applies RB 17612, then L 17613. Branch
after 17610; independently replace 17611–17613 with every L/R/B/Down combination,
leaving A released. There are 16^3 = 4,096 tuples, split into batches of at most 900
variants, each with a no-op: **4,101 explicit entries** across five batches.
Preserve all other inputs, including the original initial hop and later route.
Evaluate after 17626 (just before the next jump), comparing X/fraction/speed and
full RAM equality. The unchanged control is X 4202.5625 at that endpoint.

Retain leaders and distinct relevant physics states; extend a bounded selected
set to the calibrated internal axe predicate (world 7/level 3/mode 2/task 0), then
require original-start FCEUX before any gain claim. A source-informed follow-up
family will be defined before execution if the short screen leaves a concrete
state distinction to test. Raw trials stay in ignored `local/experiments/E017/`.

## First result and second family, defined before execution

All 4,096 Down-family variants were screened. None leads R000 at 17626; eight
non-noop entries tie X 4202.5625, speed 40 and the exact baseline RAM hash. Thus
no distinct positive force/facing state remains at this endpoint in that family.

The next state opportunity is a fresh jump immediately after the running-cap
boost, while facing still differs from movement. Replace Down in the alphabet
with A: enumerate every L/R/B/A combination independently on 17611–17613,
again 16^3 variants plus five no-ops = **4,101 entries**. Same branch 17610 and
screen 17626; all other inputs unchanged. E004 did not allow a fresh landing jump.
A jump after an actual speed of 25 or more may preserve the running cap and
facing mismatch in air, whereas jumping before the boost is walking-capped.
This is a hypothesis until the resulting speed, position and continuation are
observed. Combined planned screening total 8,202 entries, leaving 798 of this
arm's allocation for selected continuation/diagnostic entries.

## Screen outcome and full-route representatives, defined before execution

The A-family also produces no lead by 17626. Sixteen non-noop entries tie the
baseline position/speed and exact RAM; all others trail. The Down family spans
60 distinct ending RAM hashes and the A family 136. Their union is 136: every
Down-family ending RAM state also occurs in the A family. This is equality of
2KiB RAM at the common frame, not a proof of equal full emulator state.

To avoid discarding a different Y/jump/camera setup merely because it is behind,
select the first noncontrol input tuple (lexicographic batch/trial order) for
each of those 136 ending RAM classes and replay it through 17950 with the internal
axe target world 7/level 3/mode 2/task 0. Add one explicit no-op: **137 entries**.
This selection covers all observed RAM classes, but does not certify equivalent
PPU/APU state among unselected movies. Original inputs after 17613 remain intact.
The arm total becomes **8,339 explicit entries**. Any distinct completed gain
requires independent original-start FCEUX verification by the root agent.

## Complete bounded result

The 137-entry continuation contains no earlier axe event. Only its no-op and
R000-identical representative complete at 17867; 135 representatives do not reach
the target by 17950 with their inherited later inputs. This is a bounded negative
result, not a death or impossibility claim. No changed class reaches the finish
earlier. The eight Down-family and sixteen A-family local ties all converge to
the baseline RAM at 17626, rather than offering a distinct measured setup lead.

Retain three diagnostic inputs and inspect them from original start with the
existing E015 read-only physics probe: (1) pressing Right on the landing frame
instead of neutral loses 0.5 pixels by 17626 despite speed 40, (2) adding Down to
RB 17612 cancels the effective run input, and (3) adding A to Left 17613 jumps before
the grounded facing change can occur. Baseline and three diagnostics are probed
17589–17630; these observational replays add no new controller trial entries.

## Transferable mechanism: preserve acceleration carry at the speed cap

The original-start traces explain a counterintuitive result. Neutral on the
last airborne frame preserves the fractional acceleration accumulator. Pressing
Right there does not move Mario faster, because integer speed is capped at 24;
instead, it wraps the force byte and discards the integer carry at the cap.
That leaves less carry available for the stronger grounded boost next frame.

| After frame | R000 speed / force | Landing-Right speed / force |
| --- | --- | --- |
| 17610 | 24 / 240 | 24 / 240 |
| 17611 | 24 / 240 | 24 / 32 |
| 17612 | 26 / 184 | 25 / 232 |
| 17621 | 40 / 96 | 39 / 144 |

R000 reaches speed 40 on 17621; the changed input does so on 17622 and trails by
0.5 pixels at 17626. This is not a new trick beyond R000: the baseline already
uses the favorable neutral frame. It is a reusable reason to inspect neutral
inputs at cap transitions rather than assume constant Right/B accelerates best.

The baseline's Left 17613 is equally deliberate. It is processed while grounded,
changes facing to Left without reducing the integer speed below 26, and movement
then carries Mario off the pipe into the falling state. From 17614 onward the
facing mismatch doubles running friction to 456/256 raw-speed units per frame.
A fresh Left+A 17613 enters jumping before ground-facing update; facing stays
Right and friction stays 228/256. It is 4.375 pixels behind, speed 33, at 17626.
Down added to RB 17612 instead cancels effective horizontal input, fails to set
the running timer, and leaves a walking-capped route 10.3125 pixels behind.

Simple force inheritance from the preceding water room is also blocked by the
normal area reset: `InitializeArea` (2135) calls `InitializeMemory` (2254), clearing
speed, force and cached absolute speed; its timer loop clears RunningTimer.
Root's original-start FCEUX trace confirms force 200 at 17466 becomes 0 by 17468,
and speed/force/absolute speed/subpixel are 0 at 17588–17589. A different reset
bypass would need independent evidence; ordinary earlier water inputs cannot
be assumed to preserve that accumulator into this startup.

## Reproduce and audit

Generate the five parts 0–4 for each family with
`generate.py --family down|jump --part N --out NEW.json`, then run the unchanged
`scripts/try_inputs.py --config NEW.json --out NEW-RUN`. `continue.py` reconstructs
its selection from the ten completed short-screen outputs; regenerate those
before reproducing the continuation. The four diagnostic traces reuse
E015 `fast-continuation/probe.py` with `--start 17589 --end 17630`.

`summarize.py` checks exact reproduction of every config, no-op RAM/movie
identity, pinned shared-tool hashes, original-start probe hashes and all final
counts. `screening.csv` contains every explicit entry with physics RAM fields;
`end-states.csv` preserves the 136 selected classes; `selected-checkpoints.csv`
records the decisive original-start states. ROMs, bulk outputs and full traces
remain local and ignored. The three retained FM2s are negative diagnostics,
not complete runs or record candidates. These bounds do not exclude another
initial hop, a different landing window or a materially different acceleration
mechanism elsewhere in the game.
