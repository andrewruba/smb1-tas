# E032 — Bound underwater startup steering beyond fixed stroke timings

## Defined before execution

Parent R000, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
No model search, new emulator input trial, or gain has been executed at this
definition stage. Root commits this exact finite plan before execution.

E030 tested 101 policies, including only 12 first-stroke times and four sustained
LR switch times. It did not exhaust arbitrary facing, neutral, filtering or
stroke histories. This experiment asks the broader horizontal question with a
finite state model, then checks its calculation against real controller inputs.

R000 starts water control at frame 16719, X 56, speed/force/cached speed 0,
facing/moving 1, grounded. It first reaches speed 24 at 16748 and retains it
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
