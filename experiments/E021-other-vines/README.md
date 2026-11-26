# E021 — Four other vines, obstacle traversal and route timing

## Final result

**No new TAS record. R000 remains the project best at displayed axe frame
17868.** Controller-only setups produce persistent 145-pixel frame-to-frame
placements at all four vines, with useful obstacle continuations. Selected
routes also reach each next level in pinned, original-start FCEUX playback.
None improves the published research parent's next-level arrival, and that
parent visits levels omitted by R000.

| Vine | Persistent placement and obstacle result | Next playable level | Arrival versus research parent |
| --- | --- | --- | --- |
| 2-1 | X1321→1466, landing on the overhead bridge edge; subsequent movement crosses the pit and an ordinary jump clears later terrain | 2-2 at10716 | 231 frames later than10485 |
| 3-1 | X2089→2234, landing on the upper staircase; selected setup has taken ordinary damage and uses small Mario | 3-2 at19855 | 643 frames later than19212 |
| 5-2 | X1353→1498, past a brick row and over the pit; Right+B reaches its far bank | 5-3 at37157 | 231 frames later than36926 |
| 6-2 | X1289→1434, past two solid pipes; the published route already uses this trick | 6-3 at44322 | Tie |

The abnormal placement instruction itself adds 131 pixels after an ordinary
14-pixel vine-side movement, giving 145 pixels over the whole observed frame.
These are real persistent placements, not a transient position followed by a
camera clamp. They do not teleport to a flag or axe: fixed destinations remain
far short of the ending. The completed routes reach flags with later ordinary
inputs. Higher contacts enter ordinary cloud areas and do not advance levels.

Search coverage: **4,536 explicit grid entries**, including the unchanged
reference observation, inherited noops and duplicate movies; automatic
direct/restored controls are additional. Per-arm counts are 815, 569, 566 and 2585.
Three separately bounded route-repair beams expanded **48,064 action branches**
against a declared 90,112 ceiling; these expansions are not additional complete
grid movies. Beam pruning is heuristic and these results do not prove optimality.
6-2 briefly gained 1/8 pixel, but valid landing repairs only tied its original
next-level arrival. No tested family produced a faster next-level start.

Eight original-start FCEUX replays verify four placement mechanisms, the 6-2
fractional repair, and three completed suffixes. The first five replays match
all 45 common native trace fields across 3,271 overlapping frames. Beam suffixes
have independent FCEUX event verification, not a native per-frame identity
claim. Compact evidence and reproducible checks:

- [Placement and repair validation](verification/README.md),
  [completion validation](finish/README.md), and their immutable evidence bundles.
- [2-1](two-one/README.md), [3-1](three-one/README.md),
  [5-2](five-two/README.md), [6-2](six-two/README.md): plans, negative results,
  selected attributed FM2s and native evidence catalogs.
- [R000 route relevance](ROUTE_RELEVANCE.md): these normal detours add levels;
  R000's faster wrong-warp entrance does not spawn the vine required by E020.
  This is a source-supported limitation of the tested routes, not a proof that
  every other controller strategy is impossible.

The local 4.55-second slow-motion clip
`local/experiments/E021/fceux-five-two-gap-001/gap-teleport.mp4` shows the 5-2
placement and safe far-bank landing. Its hash, source frames and presentation
settings are retained in `verification/evidence/summary.json`; video stays
ignored and is not a timing artifact. Selected completed FM2s are verified only
through the recorded next-level starts, not their later inherited suffixes.

## Original pre-trial plan and historical amendments

The following plan was committed before trials. Its future-tense instructions
describe that starting point; the final results above supersede its untested
hypotheses. No record promotion was made.

## Objective and starting evidence

Parent record: R000, calibrated displayed finish 17868. E020 demonstrated a
145-pixel persistent displacement at the generated 4-2 warp-area entrance vine,
and 42 frames against a matched local route, but still reached 8-1 672 frames
later than R000. This experiment tests the four remaining stock vine blocks
using controller inputs only, including simultaneous directions.

Hypotheses from the byte-identical disassembly: facing0 can place Mario at
1466 in 2-1, 2234 in 3-1, 1498 in 5-2, and 1434 in 6-2 without rewriting his
page. Facing3 produces the corresponding column-minus-one position. Actual
results also depend on the left-edge facing guard, camera clamp, attachment
height, collision order, loading and landing. The 6-2 target crosses two pipes;
5-2 lands within a gap; 3-1 approaches a staircase. These are source-derived
hypotheses until emulated. No arbitrary RAM setup or post-victory hard-mode
level selection is used.

## Research parent and attribution

R000 skips all four levels. To obtain legitimate original-start prefixes,
use HappyLee and Mars608's published warpless TAS [3728M](https://tasvideos.org/3728M),
with [author notes](https://tasvideos.org/5975S). The authors already describe
using L+D+R for a 6-2 vine teleport. We do not claim novelty for that technique
or adopt the warpless movie as this project's benchmark.

The public Download link supplied a ZIP, retained locally as
`local/experiments/E021/reference/3728M.zip`, SHA256
`b099672b65a9305ce6deef16fcf8a1ca106b1a8c7c904d90ed3fab5a081185d3`.
The extracted `happylee-mars608-warpless-3728M.fm2` has 67117 input rows, SHA256
`a9a3403b639cd30bd06d721ebb44449555ac64f979d95b3ce1c77642bc4ba423`.
Its ROM checksum matches the pinned original PRG0 game, NTSC and original PPU.
Replay compatibility is to be checked before deriving setup claims. Preserve
its reset sequence and both controller streams. Keep the external parent local;
retain attribution and hashes with selected modified movies.

## Initial observation and bounded search policy

First commit this plan, then replay the unchanged parent with the E021 native
observer: branch3/end67130, one explicit inherited noop plus automatic direct
and restored controls. Log actual level arrivals, vine activation/contact,
camera and player state, player size/status, and ending events. This is one
configured observation entry, not a changed controller trial.

Allocate up to 4096 explicit controller entries per vine (16384 total), plus
2048 route-transfer/continuation entries. If an input search tree is needed,
define and commit its action set, depth, width and expansion ceiling before
running it; report expansions separately from complete movie entries.
Every adaptive family gets an exact committed parent hash, branch, horizon,
input windows and objective before execution. The initial budget is a ceiling,
not a promise that every combination is useful or exhaustive.

Prefer the shared bounded harness for simple targets. E021's experiment-local
copy of E020's worker is used when per-frame vine/camera/loading evidence is
needed; shared tools stay unchanged. Full savestates restore each trial, with
direct/restored baseline and explicit noop controls. Both opposite-direction
button pairs remain intact. Observers only read game state.

First obtain attachment and compare ordinary-side and malformed-facing masks.
Then vary height, horizontal/camera preparation, Up/Down timing, repeated
attachment and follow-up steering to maximize useful persistent displacement.
An obstacle skip requires actual terrain and before/after collision evidence,
survival and a playable continuation. A transient X spike, paused state or
walking underneath decorative scenery does not qualify.

## Scoring, validation and R000 relevance

Record original movie clock, world/level/area, positions, speed/facing, camera,
climb timer, landing, and real next-playable destination. For an ending claim,
require the actual flag/axe state and subsequent completion. Compare matched
ordinary and teleport routes from the same full start state and include all
setup, loading, fireworks and interval waits. Boundary deficit is unknown until
measured. Neither reaching a higher X nor beating the warpless parent locally
establishes a faster R000 route.

For any promising route, test legal transfers from R000's warp choices or
another original-start route and account for the entire detour. Retain useful
partial gains. Only a full original-start pinned FCEUX replay through the
calibrated displayed axe endpoint and ending can promote a record. Keep R000
unchanged unless such a candidate actually wins. Selected mechanisms receive
independent original-start FCEUX checks even if they cannot improve R000.

All bulk movies, traces, states and media remain in ignored
`local/experiments/E021/`. Selected modified FM2s, compact evidence, scripts,
source facts and bounded conclusions belong here. No experiments have run at
this initial plan stage.

The initial branch2 observer request was rejected by harness validation before
emulator launch. Corrected to its minimum branch3; no input trial ran.
