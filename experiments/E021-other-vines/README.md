# E021 — Four other vines, obstacle traversal and route timing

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
