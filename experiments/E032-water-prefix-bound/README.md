# E032 — Bound underwater startup steering beyond fixed stroke timings

## Result: the broader horizontal bound ties R000

The completed finite relaxation matches R000's exact X on **every frame from
16720 through 16760**, with zero maximum lead. It expanded 120,897 transitions,
evaluated 156,672 raw choices over 2,448 cached keys, and retained at most 2,632
states in one frontier. Neither computational limit was reached. This covers
arbitrary sequences of the declared horizontal controller/filter classes,
including first-stroke timing gaps left by E030, within the model's scope.

The 17 distinct actual controller movies also completed. Only the inherited
no-op reaches the axe, at 17867; all 16 changed histories have no positive
same-frame initial-water X lead and no axe by 17950. No conditional entries
were run. Full-state restoration and repeated baseline controls passed in both
the harness and the unchanged observer.

The byte model matches **731 real-game horizontal updates with zero mismatches**
across the automatic baseline plus the 17 explicit histories. These include
362 ground and 369 swimming updates, 35 with negative starting speed, 43 with
Down filtering, 130 low-speed skid cases and 163 with no horizontal direction.
Those coverage categories overlap. Seven updates fall outside the stated
collision/clamp/control scope and are explicitly excluded; they are not counted
as matches. Accepted jumps come from observed vertical state, so this validates
horizontal order and byte arithmetic rather than a vertical movement model.

Two original-start pinned FCEUX replays independently check the retained
`sustained-l.fm2` and `sustained-rda.fm2` histories over 16719–16760. Each initial
branch matches all 2048 RAM bytes; all 82 subsequent frames match all 52 native
RAM watches. Frame numbers are not counted as RAM fields. Read-only instruction
snapshots retain the negative-speed and filtered-input physics order. These are
diagnostics of failed routes, not full-run improvements.

The upper-bound result does not exclude a new collision, object displacement,
room transition or different entrance state. It does establish that the missing
3/16 pixel cannot come from another noncolliding steering/facing/stroke timing
sequence in this defined startup model. In the modeled system, speed cannot
bootstrap from at most 24 to the cached-25 running branch: both reachable caps
are at most 24, neutral preserves speed, and skid clears it. R000 already travels
at that cap after 16748, so a later noncolliding physics-only catch-up has no
remaining faster-speed branch. Geometry and extra position writers remain
outside this conclusion.

## Defined before execution

Parent R000, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
The original definition below was committed at `0270f6d` before execution.
At that stage no model search, new emulator input trial, or gain had been
executed. The later initial-tuple assertion correction is recorded separately
at the end of this document.

E030 tested 101 policies, including only 12 first-stroke times and four sustained
LR switch times. It did not exhaust arbitrary facing, neutral, filtering or
stroke histories. This experiment asks the broader horizontal question with a
finite state model, then checks its calculation against real controller inputs.

R000 starts water control at frame 16719, X 56, speed/force/cached speed 0,
facing 1 / moving 0, grounded. It first reaches speed 24 at 16748 and retains it
through 17414. At 17414 its X is 1074.8125, only 3/16 pixel short of the side
probe's integer X >=1075 gate. Pipe entry is 17415, final control 17589, internal
axe 17867 and calibrated displayed finish 17868. A real startup lead could
matter even when substantially smaller than one pixel.

## Source-backed horizontal relaxation

The verified PRG0 source in `external/smb1-disassembly/src/prg.asm` supplies:

- Input filtering at 4357–4398: grounded Down+horizontal clears effective LR,
  while saved raw input still reaches skid logic.
- Ground/water dispatch at 4735–4802: both run animation/skid and update facing;
  ground neutral applies friction, swimming neutral skips it.
- Jump and physics at 4910–5048: water ground selects cap 16, ordinary swimming
  cap 24; cached absolute speed >=25 has a separate running branch. Running
  state can change friction and must remain in the key.
- Skid and byte friction at 5058–5135: retain negative speed, fractional force,
  stale absolute speed during neutral coasting, and raw saved-mask effects.
- Horizontal movement at 6487–6537: signed speed adds exact sixteenths of a
  pixel; this calculation does not read the absolute X position.

`model.py` starts from the entire recorded E030 branch RAM, checks its initial
horizontal tuple, and explores frames 16720–16760 inclusive. At every frame it
permits 16 effective controller classes: all four LR values, Down absent/present,
and another saved non-A button absent/present. Up and B are equivalent in these
horizontal branches. A is represented by a *free* choice of ground/swim state.
Grounding for the input filter and grounding at physics are independently free,
giving 64 relaxed choices per state. This admits more histories than real jump
and landing geometry can realize, including impossible instantaneous landings.

The key is `(speed, force, cached absolute speed, facing, moving, running flag)`.
Water area, normal engine and collision bits 255 are fixed. For identical keys,
keep only the greatest exact X in 1/256-pixel ticks. This is valid only inside
this translation-invariant horizontal model: future horizontal changes do not
read X or its fraction. No geometric collision, clamp, whirlpool, platform,
vine or transition writer is represented. Do not apply that dominance rule to
full emulator states or claim global route optimality.

Hard limits: 41 frames, at most 200,000 retained states in a frame and at most
20,000,000 expanded unique transitions. Cache equivalent transitions, retain
per-frame maximizing histories and counts, and stop as inconclusive if a limit
is reached. A completed bound that never leads R000 closes only this modeled
noncolliding startup family. A positive upper bound is a hypothesis requiring
real controller reachability, not an achieved lead.

## Seventeen independent controller histories for model checks

`generate.py` pins `validation-inputs.json` and all full-movie hashes in
`plan.json`. Branch after 16719; every trial runs through 17950 with the original
suffix, both controllers and reset bytes preserved. No pause/menu inputs.

1. One inherited no-op.
2. Six complete-mask holds on 16720–16760: R, LR, L, RD, RDA, or B.
3. Two alternating LR/R sequences on 16720–16760, with eight-frame A holds
   beginning at 16720 or 16742.
4. Five E030-like first-LR / R-until-16736 / LR-16737–16748 / neutral-through-
   16801 histories, with eight-frame A holds at the previously omitted starts
   16721, 16725, 16729, 16731 or 16735.
5. Three inherited histories replacing only 16737 by RD, B or neutral.

The shared bounded input harness provides original-start movies and full-state
restoration checks. The unchanged-input observer is copied locally from E030
because shared terminal reports lack per-frame water/skid state. It adds no
new policies and reobserves exactly the same 17 inputs and horizon. Automatic
direct/restored controls are additional and separately counted.

`validate.py` compares the model step against real pre/post states through 16760,
using observed accepted jumps only to select the horizontal physics dispatch.
It checks speed, force, absolute speed, facing, moving, running flag, both cap
bytes, both friction bytes and exact X. It explicitly excludes side-collision,
non-water, non-control and left-clamp frames. It reports real ground/swimming,
negative-speed, neutral-direction, low-speed-skid and Down-filter coverage.
An unexplained mismatch blocks any model-bound claim. Existing E030 histories
can supplement this but cannot replace the new synthetic input checks.

## Conditional payoff and stopping rules

If the complete validated model does not lead, stop this arm; do not spend the
conditional allocation on another timing grid. If it leads, inspect its exact
choices to find a realizable vertical/input setup. Define and commit that finite
family separately before executing, up to 512 additional explicit entries.
Prioritize >=3/16 pixel lead, but retain any positive surviving position or
useful threshold/force state. Only a measured real-game gate earns floor,
second-stroke or exit repair. Repair may consume the same 512-entry allowance;
it is not a fresh unbounded allocation.

Score actual final-room readiness before 17589 and ultimately displayed finish
before 17868. A failed inherited suffix with a real lead merits a bounded
repair; a changed height alone does not. Root alone performs original-start
pinned FCEUX diagnostics and full timing. No record promotion without the
calibrated endpoint and full completion evidence.

## Exit audit motivating the setup focus

E012's 1794 late-water entries and E019's direction repairs found no earlier
final room. Loaded E025 visit-17 geometry has no coin or climbable metatiles,
only solid terrain and pipe tiles. Small-Mario side probes add 13 horizontally
and 24 vertically; the water pipe bottom occupies X1088–1103/Y128–143. Entry
requires state 0 and facing exactly 1. The current run enters on its first
horizontal threshold frame, so changing height alone cannot move that gate.

`PlyrPipe` at 11306–11325 sets ChangeAreaTimer to 52 for nonzero X low nibble.
`PlayerBGCollision` exits immediately for engine <4 (11100–11107), so subsequent
engine-2 pipe animation does **not** refresh that timer. `SideExitPipeEntry`
decrements it once each frame (4517–4525). E030's existing observed timer is 0
before entry, 52 at 17415, then 51/50/49. A hypothetical first-entry nibble-zero
timer skip would leave 0 and underflow on the next decrement; it would not
remove the delay. This corrects the earlier E012 prose suggesting later refresh.

Ordinary water enemies route directly to injury before the land-stomp branch
(10525–10555); R000 is small Mario. B cannot select the land running-timer path
because AreaType 0 branches around it. Area initialization clears horizontal
state and whirlpool/cannon records; the water area's object stream has no hole
objects that could install a whirlpool. Those source exclusions do not cover
an unshown arbitrary object-state mechanism.

## Reproduction after root's plan commit

```sh
python3 experiments/E032-water-prefix-bound/generate.py
python3 experiments/E032-water-prefix-bound/model.py --out local/experiments/E032/model-001
python3 scripts/try_inputs.py --config experiments/E032-water-prefix-bound/validation-inputs.json --out local/experiments/E032/validation-001 --timeout 180
python3 experiments/E032-water-prefix-bound/observe.py --run local/experiments/E032/validation-001 --out local/experiments/E032/validation-observed-001
python3 experiments/E032-water-prefix-bound/validate.py --run local/experiments/E032/validation-001 --observed local/experiments/E032/validation-observed-001 --out local/experiments/E032/model-validation-001.json
```

Bulk outputs remain ignored. Retain compact deterministic bounds, validation,
source hashes and selected actual FM2s with honest outcomes. A relaxed model
witness is never labeled a controller movie.

The completed compact catalog is checked without launching emulators:

```sh
python3 experiments/E032-water-prefix-bound/catalog.py
python3 experiments/E032-water-prefix-bound/verification.py
```

[bounds.csv](evidence/bounds.csv) records all 41 exact maxima against R000;
[maximum-witness.json](evidence/maximum-witness.json) retains the final relaxed
maximizer. [screening.csv](evidence/screening.csv) has all 17 actual input movies,
initial-water leads, transition outcomes and terminal RAM hashes.
[native-model-summary.json](evidence/native-model-summary.json) retains all model,
validation, control, failed-preflight and source provenance. Selected native
[checkpoints](evidence/checkpoints.csv), independent
[verification](evidence/verification.json) and
[instruction checkpoints](evidence/instruction-checkpoints.csv) retain the
decisive state. No conditional input trial or record promotion was warranted.

## Initial model preflight correction

The first model launch stopped before expanding any state: its checked initial
tuple incorrectly expected moving direction 1. The actual recorded 16719 branch
has moving direction 0, while facing is 1. The source leaves movement direction
untouched when speed is zero. The assertion and prose were corrected to match
that original RAM; the start state, frame bounds and inputs were not changed.
The failed `model-001` output directory is preserved; the completed search uses
a fresh directory. This is an implementation correction, not a gameplay result.

## Post-search audit: later water collisions and position writers

After E038 closed, a separate **read-only audit** inspected the later water
route. It added no controller trials, model cases or emulator replays and does
not extend the finite model to collisions. Existing source and trace evidence
gave no new supported mechanism worth another bounded search.

The original-start R000 FCEUX trace at
`local/experiments/E025/fresh-r000-001/trace.csv` shows **666 consecutive updates,
16749–17414 inclusive**, each advancing exactly 1.5 px from its preceding frame.
All those samples retain raw speed24, collision bits255 and side timer0. The
ground contacts at 16801 and 17054 do not lose horizontal distance. At 17414,
X1074.8125 remains 3/16 px below the integer X1075 side-probe threshold; first
pipe engine2 is 17415. These are observations of R000, not bounds on every route.

The source provides a separate displacement argument. `ImpedePlayerMove`
(11547–11589) adds +1 X only when post-physics signed speed is at most zero,
then clears speed. Including ordinary horizontal movement, that branch advances
at most 1 px in a frame without another position writer. Positive speed either
skips the positive push or receives a negative ejection. One background pass
returns after its first ejection; it does not chain several pushes. Floor
alignment and the ceiling response change vertical state rather than adding X
(11153–11235). These branches cannot improve a capped 1.5 px baseline update
from the same starting position. This is a source argument, not a collision
extension of `model.py` or evidence that an earlier setup can never matter.

The matching route triggers are also absent in the existing evidence:

- Visit17 logs all 80 loaded columns0–79. Their complete metatile set is
  `00,12,13,14,15,62,6b,6c`: no coin, climbable or spring tile. Coin-contact early
  returns at 11153–11199 therefore have no coin to consume on this loaded route.
- The actual `L_WaterArea3` stream has no row-$0c hole object. The existing
  frame16719 FCEUX RAM has zero in all whirlpool/cannon bytes `$046a–$047d`.
  `Hole_Empty` installs those records (3804–3831), and `ProcessWhirlpools` skips
  zero-page records (5375–5456). Its alternating-frame horizontal pull has no
  matching trigger here. The RAM comes from the retained `sustained-l` replay
  **before its first edited input**; its complete input prefix through16719 is
  checked against R000, not its whole movie.
- The trace's active enemy IDs are7,13,27,29 (squid, piranha and firebars), with
  small Mario throughout. Ordinary water contact reaches injury before the
  land-stomp branch, then `KillPlayer` (10505–10619). No carrying platform or
  useful horizontal contact boost was identified on this route.

[downstream-audit.json](evidence/downstream-audit.json) records exact source and
trace paths/SHA256 hashes, compact checkpoints, source-range hashes, tile data,
initial whirlpool bytes and explicit exclusions. `downstream_audit.py` rebuilds
those observations from existing files; the main catalog now checks it too:

```sh
python3 experiments/E032-water-prefix-bound/downstream_audit.py
python3 experiments/E032-water-prefix-bound/catalog.py
```

E012 covered late pipe input families, E030 startup stroke policies, and E032
the defined noncolliding horizontal relaxation. This later audit inspected
other source branches without relabeling any of those searches as exhaustive.
A different entrance, earlier collision/input coupling, power-up route or
unshown object-state mechanism remains outside the conclusion. No global
optimality or additional finish result is claimed.
