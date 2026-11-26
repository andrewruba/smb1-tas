# E020 — Controlling vine displacement

**Confirmed in original-start FCEUX: a persistent 145-pixel vine teleport and
a 42-frame saving to the next playable area.** At the warp-area entrance vine,
LR while attached on the left moves Mario from X57 to X202 without changing his
page. A neutral continuation lands normally and remains there through 8250.
The displacement is 131 pixels beyond the normal side switch. The landing is
on ordinary floor; this does not demonstrate teleporting through a wall or gap.

The [placement arm](placement/README.md) retains selected movies, precise height
bounds and native evidence. [Independent FCEUX checks and video](verification/README.md)
confirm persistent placement, the pause limitation and flagpole normalization.
All 256 next-frame gameplay-mask probes on the original large displacements
clamp immediately; four pause controls merely defer the clamp 45 real frames.
The [ending arm](ending/README.md) tests 386 near-ending input variants: 370
enter an ending routine on the baseline event frame, with facing 1. The other
16 do not enter an ending routine within the tested horizon.
[Other-trigger audit](OTHER_TRIGGERS.md) separates other stock vine geometries
from unverified routes and explains why this is not a freely aimed ability.

The [continuation arm](continuation/README.md) compares direct normal movement
from the same area arrival against the teleport route, counting its setup cost.
Pinned FCEUX confirms that the lead survives ordinary jumps over the staircase,
roof traversal, the return to the left warp pipe, and loading into correct 8-1:
normal movement reaches control at frame 8647; teleport movement at 8605.
Both have the same destination, player position/speed, camera and interval phase.
This is a matched local route comparison, not a claim of optimal play or identical
full emulator state. R000 reaches that event at 7933, so the teleport route is
still 672 frames slower than R000. No full-run improvement is claimed.

## Completed scope and retained result

| Arm | Explicit input entries | Bounded result |
| --- | ---: | --- |
| Arrival and placement height | 41 | Three sampled heights retain X202; lowest setup independently verified |
| Large-teleport clamp | 264 | All 256 active-input variants clamp; pause only defers |
| Ending windows | 386 | No malformed placement or earlier ending event in the two windows |
| Matched continuation | 328 | Correct 8-1 at 8605 versus 8647, independently verified |
| Total | 1019 | Includes configured noops and duplicate movies; automatic controls are additional |

[Results](results.csv) records the matched route timing. The selected
[normal movie](continuation/candidates/normal-to-8-1.fm2) and
[teleport movie](continuation/candidates/teleport-to-8-1.fm2) retain their original
start sequences. [Verification evidence](verification/evidence/continuation-summary.json)
records hashes, matching native/FCEUX observations, and the comparable arrival
fields. Replay stops at 8700; the later inherited movie suffix is unvalidated.

The smaller effect is controlled by vine geometry, facing and camera placement;
it is not freely aimed. Four other stock vines have promising calculated
destinations, but those setups are not replayed. No direct ending teleport was
found. This bounded experiment stops with a verified local gain and clear
remaining route hypotheses; R000 stays unchanged and no record is promoted.

The plans below and in each arm were committed before their respective trials.
Their future-tense language records the original plan, not unfinished catalog work.

Parent record R000; setup parents are the full original-start E019 selected
movies. User requests preserving the teleport, invoking it elsewhere to skip
obstacles, and reaching an ending condition. Only controller inputs and
read-only observers; no ROM/RAM patches or emulator modifications.

## Source hypotheses and objectives, before trials

1. **Survive without needing to disable the clamp.** PutPlayerOnVine rewrites
   the player page only when the collision-buffer low address byte is zero.
   A vine at another column still uses the invalid-facing low-X table result.
   The normal 4-2 warp-area entrance vine is at X64, column4/page0. Facing0
   predicts low X202 with unchanged page0, inside camera0's permitted viewport.
   E019's facing3-high movie reaches control at7885, X75/Y152. Reverse to the
   vine, set facing1, clear the side-switch timer, then LR to0. Establish actual
   attachment first; then test height, landing, repeated use and downstream
   warp. A durable displacement and useful obstacle crossing are distinct from
   a full-run saving. The first platform, not a warp pipe, is near X192.
2. **Direct clamp controls.** From each E019 displaced state, enumerate ordinary
   gameplay masks for the next frame and a pause/resume control. ScrollLock and
   side-collision timer skip camera advancement, not the clamp. Pause may retain
   the page in frozen real frames; that is not sustained active traversal.
   Log player/camera pages, game frame, pause state, engine, and loading state.
3. **Alternate/ending triggers.** Audit all climbing callers and actual ending
   predicates. Initial flagpole contact normalizes facing1; engine5 overrides
   user input. Axe collision occurs before vine placement and is not retested
   afterward in the ordinary background-collision call. Test representative
   baseline pole contacts and preserve source facts separately from what is
   actually replayed. A large X value alone is not an ending condition.

Primary metrics: first persistent post-clamp displacement in the same area;
actual collision/landing/obstacle outcome; correct next playable destination.
An end-level claim requires the real flag/axe state and a valid continuation.
Final run comparison remains the calibrated displayed axe endpoint17868; no
promotion without complete original-start pinned FCEUX verification. Frame-rule
deficit for new routes is unknown.

## Bounds and initial family

Overall ceiling4096 explicit entries: up to2048 for alternate-vine setup and
continuation, up to512 direct clamp controls, up to512 ending/alternate-trigger
tests, and1024 reserved for a documented extension after reproduction. Every
adaptive family must be defined and committed before running. Explicit noops
count; direct/restored baselines and read-only re-observations remain separate.

First `arrival` family: parent
`experiments/E019-code-inconsistencies/vine/candidates/facing3-high.fm2`
(SHA256 `e28efff0e07b0362575287a1cff34e00df86562cf9f7a883a3ca2772a9fd5902`),
branch7885/end8080. Explicit inherited noop, neutral throughout, or Left for
8/16/32/48 frames from7886 then neutral:6 entries. Goal is a measured normal
attachment/side state at the entrance vine, not an assumed teleport.

The experiment-local worker extends E019's read-only per-frame observations
with pause, camera/parser and area state; the shared bounded harness lacks
these observations and remains unchanged. Full savestates restore each trial.
Native screening uses the pinned nesl build and original ROM; selected effects
will be independently replayed in pinned NTSC/original-PPU FCEUX. Keep selected
FM2s and compact results here, bulk output under ignored local/experiments/E020.

No trials have run at this plan stage. See the subsequent arm notes and evidence
for bounded results; untested paths are not ruled out.

## Alternate-vine height family, before execution

The6 arrival entries reproduce attachment at7890. `left-8.fm2` gives a stable
left-side attachment at7894: X57,Y154,facing1,state3,ClimbSideTimer0, camera0.
Use that full parent from local/experiments/E020/arrival-001/candidates/.
Branch7894/end8250. Hold Up for0..128 frames in steps of8 from7895, then
one frame of LR (predicted facing0/X202) or Right (normal side switch),
neutral afterward.34 combinations plus inherited noop =35 entries.
Score actual position persistence, vine detachment height, landing/death and
camera/area state. This compares the same climb timing with a normal switch;
it does not assume the displaced Mario is high enough to land on the platform.
