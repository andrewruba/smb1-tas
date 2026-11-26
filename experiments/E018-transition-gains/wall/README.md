# E018 raised-pipe transition gains

Prepared before trials; await the root plan commit and explicit GO. Parent R000,
SHA256 `66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
This arm owns at most **5,232 explicit input entries**: airborne841, early-ground
4,101, and conditional upstream290. The shared594-entry reserve is not allocated
to this arm. Configured controls and repeated horizons count. Read-only observers
are separate; replaying any new candidate is a new explicit entry.

Only an actual earlier correct room (before16354), and eventually a calibrated
8-4 finish before17868, is a timing gain. Position, force, a new airborne-entry
path, and an earlier unsuccessful Down pulse are diagnostics. Preserve distinct
physically reachable setups, including temporarily slower states; never promote
local X as a record. Pause broad screening and tell root immediately if a pipe
entry or correct room advances. Root owns independent FCEUX and full-run repair.

## Source hypothesis and first family

On grounded frames, Down plus horizontal input clears LR and UD before movement
(`prg.asm:4382–4390`). That filter is skipped when the frame begins airborne.
`LandPlyr` then calls `HandlePipeEntry` before clearing Player_State
(`11221–11233`). A later walljump landing may therefore preserve Right movement
while pressing Down on the landing frame. The prior grounded near miss is
X2435.9375 after Down16183; its Right-only counterpart reaches2436.0625. This
is a hypothesis, not evidence that an airborne entry is feasible or faster.

`airborne.py`: branch16160/end16420; keep the original approach and horizontal
recovery (first Right16166). Clear A16164–16188, then freshly hold it from16164
for2–8 frames, preserving directional inputs. Switch to RB at16174–16181 and
continue through the frame before the selected pipe pulse. On16181–16185 set
exactly D, RD or RBD; this overrides all other buttons on that frame. Use neutral
from the following frame through16188. The continuous RB range explicitly
replaces the old Down16184 even when testing16185. Later R000 inputs resume.
**7×8×5×3=840 tuples plus one no-op=841 entries.**

The hold2/switch16180/Down16183/D tuple exactly reproduces E017's known near miss;
Down16184 reproduces its valid room-tied movie. `prepare.py` checks full FM2 bytes
against both retained movies without an emulator. Grounded RD is a negative
control. Confirm a claimed airborne mechanism with state at the beginning of the
input frame, filtered LR/UD and grounded/engine3 state after that frame. Generic
end-of-frame scratch RAM is not a foot-metatile observation; instruction-site
foot evidence belongs to root's selected FCEUX check if needed.

Every trial targets world7/level3, mode1/task3/engine8, castle area3, pointer101,
entrance12 and X page12. Destination fields alone can match in the old room.
Follow all entry animations through16420, recording survival and destination.
The48-frame pipe timer suggests a one-frame entry gain might survive, but only
measured next-room readiness can establish it.

## Second family, only after the first is evaluated

`early_ground.py`: original R000 after16174, confirmed grounded at X2423.125/Y64,
speed15, force192, facing2/moving1. Independently enumerate N/L/R/LR/B/LB/RB/LRB
on16175–16178; keep LR16179, RB16180–82, D16183, neutral16184–16188. Horizon16420,
same complete target. **8^4=4096 tuples**, split900/900/900/900/496 with one no-op
in each: **4101 entries**. E017 independently varied only the final four ground
frames; it did not enumerate these first four.

Retain useful grounded16178 states by position, speed/force, cached speed,
facing/moving, running state, grounding and collision state. The existing finite
ground model may rank tails for valid flat-ground states, but any new emulator
verification requires a written family and root allocation from the shared
reserve. No adaptive beam engine or shared harness change is authorized.

## Conditional upstream family: not yet instantiated

Only if the first family demonstrates a useful landing arc, request root's
approval of the exact selected holds and complete parent inputs before execution.
Four real prefixes (R000; Right restore16162; first hop16075; E017 residue-o1-n15)
× two retained walljump holds × RB switch16178–16181 × entry16182–16184 × D/RD/RBD
=288 plus two controls, ceiling290. A uniform X advance can create another wall
collision near16168; couple position with measured height rather than repeating
the old brake/jump grid. Do not spend this conditional budget without the gate.

## Preparation and reproducibility

`python3 experiments/E018-transition-gains/wall/prepare.py --out
local/experiments/E018/wall-configs-001` generates all six initial configs and
validates them with the unchanged shared harness's validator, without launching
an emulator. It pins config/script/parent hashes in `plan.json`; the generated
configs are ignored local artifacts. Individual generators accept `--out`; the
early-ground generator also takes `--part 0..4`. All configs are below1000 entries.

No ROM, emulator, shared harness, earlier experiment or record files are edited.
Root commits the plan before execution. Completed evidence will record exact
counts and hashes, restored/no-op controls, selected movies and bounded limits.

## First-family result

The committed841-entry airborne family produced57 room ties at16354,64 arrivals
at16355 and720 missing targets by16420. No pipe entry precedes16184. All harness
and observer target observations agree. There are48 entries that begin the pipe
frame airborne and end grounded in engine3: hold6 enters16184; hold7 enters16185.
This demonstrates the landing-entry path but not a timing gain.

Hold3 is a potentially useful geometry seed: it lands16178 instead of16174 yet
reproduces the best grounded Down16183 position2435.9375. Its higher earlier arc
may avoid the extra wall collision caused by a shifted approach. This is the
specific reason to consider the already-bounded conditional holds2/3 family,
subject to root approval of exact prefixes/configs; no new trials yet.

Observation correction: `SaveAB` at `prg.asm:4138–4143` clears LR at the end of
each normal engine frame. The observer's `lr` column therefore records the
end-of-frame value, not LR immediately after filtering. UD, raw saved input and
before-frame state remain useful evidence, but direct LR/foot claims require
instruction-site FCEUX observations. The initial observer manifest's wording
"retained filtered LR/UD" is overbroad; this explicit correction applies to it.

## Conditional family now prepared, not executed

Root accepted hold3's matched near-miss position and higher arc as the concrete
trigger for the preallocated290-entry family. `upstream.py` now fixes holds2/3,
branch16070/end16420, four controller-derived prefixes and the already-stated
switch/entry/mask dimensions. The two explicit controls are R000 and the measured
hold3 near-miss. `upstream-plan.json` pins every prefix movie hash and exact input
differences; `local/experiments/E018/wall-upstream-configs-001/upstream-001.json`
is the validated290-entry config. These prepared prefix movies are provenance
artifacts, not additional executed trials. Await root's commit and GO for this
family; no shared reserve is used.

The requested hold6/RD same-frame landing entry is retained as
`candidates/airborne-entry-tie.fm2` for root's instruction-site FCEUX check. Native
entry16184/next-room16354 tie R000; no full-run gain is claimed.
