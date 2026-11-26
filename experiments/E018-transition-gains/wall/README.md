# E018 raised-pipe transition gains

## Completed result

**No actual timing gain in 5,232 explicit entries across 7 harness runs**
(5,152 distinct exported movies). No tested pipe entry precedes 16184 and no
correct room precedes 16354. All shared harness, ROM and emulator hashes remain
pinned; all seven no-op RAM controls and read-only replay controls pass.

| Family | Entries | Room ties 16354 | One frame late 16355 | Missing by 16420 |
| --- | ---: | ---: | ---: | ---: |
| Airborne entry | 841 | 57 | 64 | 720 |
| First four grounded frames | 4,101 | 5 | 0 | 4,096 |
| Conditional X/height setup | 290 | 25 | 0 | 265 |

The airborne input-filter bypass is real. Root's original-start FCEUX replay of
`airborne-entry-tie.fm2` observes state 1, LR 1 and UD 4 at the16184 physics hook;
Mario then lands at Y64 and enters engine 3 on that frame. End-of-frame LR is
cleared. Correct room readiness still ties 16354. The retained higher-arc near
miss also provides no gain; both movies are unpromoted diagnostics.

The joint early/late ground analysis validates 20,480 observed states across all
4,096 input prefixes, then enumerates 493,776 arithmetic cases from 381 model-state
classes. Best predicted X after Down 16183 remains 2435.9375; there are no predicted
leaders and no extra emulator trials. All prefixes are represented, including
slower force/facing states. These model classes are not full emulator-state
identities;647 richer observed field tuples are retained separately.

[run-summary.json](run-summary.json) records counts, exact config reproduction,
source/tool hashes, restoration controls and candidate provenance.
[screening.csv](screening.csv) has every explicit entry. [Model evidence](evidence/tail-model-report.json),
[model ranking](evidence/tail-ranking.csv), [all prefix members](evidence/tail-seed-members.csv)
and [observed state representatives](evidence/early-ground-state-classes.csv)
preserve the bounded search. Shared reserve used: **0**. No record is promoted.

## Plan before trials

Plan committed before trials at `8388a937291765cef97c63e0c066e1fc19a29944`;
conditional family committed at `3022450d9fa46449c8300bfc50b419f4b826b424`. Parent R000,
SHA256 `66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
This arm owns at most **5,232 explicit input entries**: airborne 841, early-ground
4,101, and conditional upstream 290. The shared 594-entry reserve is not allocated
to this arm. Configured controls and repeated horizons count. Read-only observers
are separate; replaying any new candidate is a new explicit entry.

Only an actual earlier correct room (before 16354), and eventually a calibrated
8-4 finish before 17868, is a timing gain. Position, force, a new airborne-entry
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
X2435.9375 after Down 16183; its Right-only counterpart reaches2436.0625. This
is a hypothesis, not evidence that an airborne entry is feasible or faster.

`airborne.py`: branch 16160/end16420; keep the original approach and horizontal
recovery (first Right16166). Clear A16164–16188, then freshly hold it from 16164
for 2–8 frames, preserving directional inputs. Switch to RB at 16174–16181 and
continue through the frame before the selected pipe pulse. On16181–16185 set
exactly D, RD or RBD; this overrides all other buttons on that frame. Use neutral
from the following frame through 16188. The continuous RB range explicitly
replaces the old Down 16184 even when testing16185. Later R000 inputs resume.
**7×8×5×3=840 tuples plus one no-op=841 entries.**

The hold 2/switch16180/Down 16183/D tuple exactly reproduces E017's known near miss;
Down 16184 reproduces its valid room-tied movie. `prepare.py` checks full FM2 bytes
against both retained movies without an emulator. Grounded RD is a negative
control. Confirm a claimed airborne mechanism with state at the beginning of the
input frame, filtered LR/UD and grounded/engine 3 state after that frame. Generic
end-of-frame scratch RAM is not a foot-metatile observation; instruction-site
foot evidence belongs to root's selected FCEUX check if needed.

Every trial targets world7/level3, mode1/task3/engine 8, castle area3, pointer101,
entrance12 and X page12. Destination fields alone can match in the old room.
Follow all entry animations through 16420, recording survival and destination.
The48-frame pipe timer suggests a one-frame entry gain might survive, but only
measured next-room readiness can establish it.

## Second family, only after the first is evaluated

`early_ground.py`: original R000 after 16174, confirmed grounded at X2423.125/Y64,
speed 15, force 192, facing2/moving1. Independently enumerate N/L/R/LR/B/LB/RB/LRB
on16175–16178; keep LR 16179, RB16180–82, D16183, neutral16184–16188. Horizon16420,
same complete target. **8^4=4096 tuples**, split900/900/900/900/496 with one no-op
in each: **4101 entries**. E017 independently varied only the final four ground
frames; it did not enumerate these first four.

Retain useful grounded16178 states by position, speed/force, cached speed,
facing/moving, running state, grounding and collision state. The existing finite
ground model may rank tails for valid flat-ground states, but any new emulator
verification requires a written family and root allocation from the shared
reserve. No adaptive beam engine or shared harness change is authorized.

## Original conditional upstream definition

Only if the first family demonstrates a useful landing arc, request root's
approval of the exact selected holds and complete parent inputs before execution.
Four real prefixes (R000; Right restore16162; first hop16075; E017 residue-o1-n15)
× two retained walljump holds × RB switch16178–16181 × entry16182–16184 × D/RD/RBD
=288 plus two controls, ceiling 290. A uniform X advance can create another wall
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

The committed841-entry airborne family produced57 room ties at 16354,64 arrivals
at 16355 and720 missing targets by 16420. No pipe entry precedes 16184. All harness
and observer target observations agree. There are48 entries that begin the pipe
frame airborne and end grounded in engine 3: hold 6 enters16184; hold 7 enters16185.
This demonstrates the landing-entry path but not a timing gain.

Hold3 is a potentially useful geometry seed: it lands 16178 instead of16174 yet
reproduces the best grounded Down 16183 position2435.9375. Its higher earlier arc
may avoid the extra wall collision caused by a shifted approach. This is the
specific reason to consider the already-bounded conditional holds 2/3 family,
subject to root approval of exact prefixes/configs; no new trials yet.

Observation correction: `SaveAB` at `prg.asm:4138–4143` clears LR at the end of
each normal engine frame. The observer's `lr` column therefore records the
end-of-frame value, not LR immediately after filtering. UD, raw saved input and
before-frame state remain useful evidence, but direct LR/foot claims require
instruction-site FCEUX observations. The initial observer manifest's wording
"retained filtered LR/UD" is overbroad; this explicit correction applies to it.

## Conditional family definition before execution

Root accepted hold 3's matched near-miss position and higher arc as the concrete
trigger for the preallocated290-entry family. `upstream.py` now fixes holds 2/3,
branch 16070/end16420, four controller-derived prefixes and the already-stated
switch/entry/mask dimensions. The two explicit controls are R000 and the measured
hold 3 near-miss. `upstream-plan.json` pins every prefix movie hash and exact input
differences; `local/experiments/E018/wall-upstream-configs-001/upstream-001.json`
is the validated290-entry config. These prepared prefix movies are provenance
artifacts, not additional executed trials. This family subsequently ran after root's commit and GO; no shared reserve was used.

The requested hold 6/RD same-frame landing entry is retained as
`candidates/airborne-entry-tie.fm2` for root's instruction-site FCEUX check. Native
entry16184/next-room 16354 tie R000; no full-run gain is claimed.

## Joint early/late ground analysis, defined before model enumeration

Root authorized finite arithmetic analysis of the completed4,096 early-ground
movies after the290 conditional trials. Reuse E017's exact `fromrow`/`step`
functions without changing them or the shared harness. Select real after 16178
states only when that state and every observed fixed-tail frame 16179–83 remain
engine 8, grounded, Y64, collision255. Validate the source-model fields against
all five measured frames for every such input prefix before trusting rankings.

Deduplicate only the model's explicit state tuple (X256, signed speed, force,
absolute speed, facing/moving, running flag/timer, friction bytes and cap). This
is not full game-state equivalence: retain all member prefixes and their hashes.
Enumerate neutral/R/LR/B/RB/LRB on16179–82 then Down 16183 for each representative:
at most4096×6^4=5,308,416 model cases, separate from emulator entries. The model
excludes collision, scrolling, enemies, vertical motion and room transitions;
new collision regimes cannot be rejected as globally impossible by this search.

Report actual seed/case counts, exact validation and any X>=2436 predictions.
Do not run candidate verification or spend the shared 594 reserve without root's
explicit allocation and a committed finite input config. Input histories must
remain controller-derived. A model prediction is not pipe entry or room gain.


## Final conditional and model observations

The conditional290-entry family gives25 room ties and265 missing targets; none
enters before 16184. Hold3 reaches Y72 at 16168 versus hold 2'sY73, but the shifted
`restore16162` prefix still hits the same side tile on16168 and loses speed.
Its later recovery improves relative to hold 2, yet remains far short of entry.
The earlier-first-hop prefix retains a different force state but also loses the
position advantage before the pipe. Force252 plus hold 3 repeats the1/16-pixel
near miss; it does not supply the missing carry.

A read-only check of already-completed hold 4–8 traces rejects the proposed next
"just hold A longer" boundary fix: **every hold 3–8 is still Y72 on16168**. Hold4
first gains additional integer height on16169, after the problematic collision.
For small Mario, side-probe indices17–20 use Y+$18=Y+24
(`prg.asm:12295–12307`); the lookup masks to a16-pixel row (`12339–12345`). Thus
Y72 andY73 sample the same row96; crossing requires Y<=71. This evidence did not
justify another input family or reserve use. It does not rule out a different
earlier launch, origin or collision setup.

The model was validated before enumeration against every measured fixed-tail
state 16179–83, not just the original near miss. The reused six-mask alphabet is
exactly neutral/R/LR/B/RB/LRB. Merging uses only E017's explicit arithmetic state;
all 4,096 real input histories remain listed in the member table. No model-selected
verification config was produced because no path beats the near miss.

Rebuild the completed catalog with `python3
experiments/E018-transition-gains/wall/catalog.py`. To independently reproduce
the arithmetic analysis from the ignored completed traces, run `python3
experiments/E018-transition-gains/wall/tail_model.py --out
local/experiments/E018/wall-tail-model-reproduction`. Both commands leave the
shared harness unchanged; the model script never starts an emulator. Root's
independent FCEUX section trace is under local `fceux-airborne-001` and its parent
verification catalog; trace SHA256
`2d5b141e81769feb080fc0587cbd39504045ccbeb788e61d3554ae6036d34e1f`.
