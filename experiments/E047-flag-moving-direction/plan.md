# E047 — Frozen five-entry ending pilot

Parent: R000 (`movies/reference/happylee-smb-warps-1715M.fm2`), SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
Branch after1077, horizon2600. Only the declared Right bit is added to original
neutral controller1 frames; all other bits, controller2, headers, commands and
outside rows remain byte-identical. No memory writes, resets or adaptive inputs.

| Explicit entry | Add Right on frames |
| --- | --- |
| noop | none |
| grab-right | 1288 |
| phase-six | 1234–1239 |
| phase-six-grab-right | 1234–1239 and1288 |
| early-phase-four-grab-right | 1078,1234–1237 and1288 |

The automatic baseline makes6 logical episodes and5 distinct full movies.
One baseline replay control gives the exact aggregate bound
`1077 + 7 × (2600−1077) = 11738` emulator updates. No continuation children
are defined. Trace windows are1077–1086,1175–1177,1230–1235,1280–1340,
1411–1415 and1814–1818:90 full-RAM snapshots per episode,540 total. Milestone
and terminal snapshots are additional. All outputs stay under ignored
`local/experiments/E047/pilot-001`; every episode exports a complete movie.

## Observed starting state and source prediction

Existing E017 physics/E025 route traces show1077 at X2646.6875/Y149, falling2,
raw/cache35, force8, facing2/moving1 and collision255. R000's1078 is neutral;
adding Right predicts raw36/38/40 over1078–1080 instead of35/36/38, yielding
5/16px by1081. At1176 both observed and predicted phases borrow on the Left
step, so the lead should persist. This is a source prediction, not a measured
changed prefix. The last-stair setup and all later contacts must be observed.

`PutPlayerOnVine` (`prg.asm`11424–11456) clears horizontal speed/force but
preserves moving direction and positional fraction. Both timed climbing
switches also preserve moving direction (`ClimbingSub`,4806–4854). R000 grabs
at1288, X3161.3125/Y164, moving2; after the switches1336 is X3179.3125,
facing2/moving2, raw0, cache1 and RunningSpeed40. `GetPlayerAnimSpeed` and
`ImposeFriction` (5058–5135) then spend the first walking update at raw0.
Entering the flag with moving1 instead predicts exactly1px additional progress
by1413. The source arithmetic reproduces R000's1337–1413 X/raw-speed/force
trajectory; this changed automatic walk remains unmeasured before the pilot.

Right1288 alone sees incoming raw−1/force60. Collision254 masks Right, but
the neutral-friction branch adds416 and yields raw0; moving2 remains. Six
capped Right frames1234–1239 instead change first-contact force80→168 while
preserving X/Y. The normal clip then reaches1288 with force148. Right1288
produces raw+1, updates moving1, and should preserve flag fraction.4375.
The combined predicted castle gain is1 + (.4375−.3125) =1.125px. R0001413
is X3265.625; the changed prediction3266.75 remains0.25px short of the
integer3267 castle collision threshold. It is a partial mechanism, not a win.

The added1078 lead is a deliberately measured failed coupling. It predicts
force24 at1282 before the four-frame phase overlay, then168, but its geometry
changes earlier:1281 X3155.9375→3156.25 causes right-footX+12 to enter the base
at3168 while Y161 has nibble1. `DoFootCheck`/`LandPlyr` (11180–11240) therefore
lands atY160. E025 visit4 column198, parsed1190, has base$61 atY192 and shaft
$25 atY176. The source predicts an ordinary Y160 flag grab around1282,
requiring the flag-slide wait, instead of the assumed1288 base clip. This
entry measures that prerequisite failure; its early displacement is not a
predicted next-section saving. No additional contact repair is authorized.

## Events, retention and scoring

The config records the first nearby ground state1280–1286 (Y160–176,
integerX3156–3167), first engine4/5 flag states, first StarFlagTask2, and the
StarFlagTask3→4 transition with live slot0 starID49 and its interval timer6
at$0796. R000 has the star in slot0; all timers/geometry remain ordinary game
state. The timer6 milestone is deliberately slot-specific; an unexpected
different slot is a missed predicate requiring inspection, not proof that the
ending never advanced. Full RAM and watched state accompany every event.

The primary target is correct1-2 control: world0/level1, mode1/task3/engine8,
area2, pointer192, entrance0 and Xpage0. Independent R000 reference2486 is
pinned from `local/experiments/E028/bonus-001/results.csv`; its destination is
cross-checked in E025. R000's first star2 is1414, task4/timer6 is1817; the
same-path earlier timer gate is1816, potentially yielding readiness2465 only
if the remaining loading/music conditions also hold. Actual target timing,
not fractional castle progress, scores the batch.

Retain the moving1 mechanism history and the changed first-ground history even
if they tie or miss the target. Native RAM and section events do not certify a
displayed finish or a full-run record. Any follow-up requires its own measured
checkpoint, bounded definition, review and commit. This definition requires
review, commit and explicit GO before executing the fixed five entries.
