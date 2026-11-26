# E020 — Controlling vine displacement

**Confirmed in original-start FCEUX: a different vine makes the displacement
persist.** At the warp-area entrance vine, LR while attached on the left moves
Mario fromX57 toX202 without changing his page. He lands normally and remains
there through8250. This is a145-pixel position change (131 beyond the normal
side-switch), not the transient multi-page E019 jump. The landing is on ordinary
floor; route continuation is evaluated separately below.

The [placement arm](placement/README.md) retains selected movies, precise height
bounds and native evidence. [Independent FCEUX checks and video](verification/README.md)
confirm persistent placement, the pause limitation and flagpole normalization.
All256 next-frame gameplay-mask probes on the original large displacements
clamp immediately; four pause controls merely defer the clamp45 real frames.
The [ending arm](ending/README.md) tests386 pole entries: every reached contact
uses facing1, with no earlier contact in the tested windows.
[Other-trigger audit](OTHER_TRIGGERS.md) separates other stock vine geometries
from unverified routes and explains why this is not a freely aimed ability.

The [continuation arm](continuation/README.md) compares direct normal movement
from the same area arrival against the teleport route, counting its setup cost.
Native screening preserves a50-frame lead toX600 and49 to a stair landing;
later obstacle/pipe transitions remain under investigation. No R000 improvement
or full-run completion is claimed.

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
