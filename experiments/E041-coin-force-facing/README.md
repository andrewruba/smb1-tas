# E041 — Couple free force preparation with right-facing countersteering

## Verified pilot result

The six-entry pilot at commit `4713df3` reached the new contact exactly. The
combined case grounds at **X472.0/Y176 on6789**; force alone reaches471.625,
facing/countersteer alone471.875, and the old and matched late-Right controls
471.25. All17 predicted combined checkpoints match native observations. All1683
historical control values and seven full harness/observer terminal RAM pairs match.

Original-start FCEUX independently matches33 updates across51 fields and both
2048-byte snapshots. Its instruction hooks confirm the6790 head probe reads
brick82 at X472/Y172 while rising at−4, then calls `PlayerHeadCollision`. The
brick becomes35, BlockBounceTimer becomes16 and vertical speed becomes0.
The force-only prefix change is also confirmed: among the51 watched fields,
6759 changes only force and saved input;6760–6764 change only force.
See `evidence/pilot-summary.json`, `evidence/pilot-checkpoints.csv` and
`evidence/verification.json`.

This is a verified local contact, not a route gain. The inherited next frames
still eject left, ending6790 at X471 and6791 at X470. The195-entry continuation
below restored a lower passage but found no competitive route state.

## Original six-entry definition

Six fixed controller-input entries, branch after6758 through6791, from the
complete E026 `priornone-j6767-h2-inherit.fm2`. This definition preceded execution
and was committed at `4713df3` before GO. The unchanged bounded input
harness runs these entries; the unchanged E026 Lua observer replays their exact
job and horizon, with an E041 wrapper that validates provenance and output paths.
No RAM, ROM, registers, shared tools or emulator changes are part of this pilot.

The required workflow, progress, scoring, setups, toolchain, verified source,
acceleration reference and E006 hypotheses were read. This concerns the early
coin contact and low-floor head contact, not the parked late-roof investigation.

## Distinct mechanism and source prediction

E026's coin seed collects on6785 at X468.8125/Y162 with raw speed40. Its best
tested repair grounds on6789 at X471.25, short of the head probe's X472 threshold.
Changing only the late airborne force phase while retaining facing2 can add at
most1/16px along that observed contact sequence. That narrow bound does not cover
an earlier force preparation combined with a different facing history.

R000 and this E026 parent have identical inputs through6758. Existing R000
evidence has raw speed40, force32, facing2/moving1 on6758–6764. Row6759 starts in
air. Adding Right there should wrap force32+456 to232 while speed remains capped
at40, preserving X/Y. Neutral ground6765 then predicts raw39/force72. Right+B on
ground6766 predicts raw40/force16 and changes facing to1; its animation update
sets RunningSpeed39. Left+A on6767–6768 and Left on6769 then countersteer in air,
retaining facing1. The original Right inputs6770–6774 restore raw40 by6772.

The exact predicted combined checkpoints are in `plan.json`; they are source
arithmetic, not observed results. X6784=466.9375 remains below the integer467
side-probe boundary. Coin collection6785 is predicted at X469.4375/Y162. Neutral
6786 reaches the ordinary collision at X470.9375 with force216. Left6787 creates
raw−1/force244, changes moving direction to2 and permits a +1 foot ejection.
Neutral6788 permits another +1 ejection, reaching X472.875. On6789, cached speed1
and nonzero RunningSpeed39 select friction208; facing1 versus moving2 doubles it
to416. Right adds244+416, yielding raw2/force148 and1/8px motion before landing's
−1 side ejection: **predicted grounded X472.0/Y176 on6789**. Fresh A6790 then
samples the brick at X+8=480. Whether the head contact and a useful continuation
occur remains an emulator question.

Relevant verified `prg.asm` branches: input/update order4357–4420;
ground-facing versus air movement4735–4802; cached-speed jump and friction
4910–5048; animation/skid state5058–5088; force arithmetic5091–5135;
head/foot order11149–11235; ejection and speed reset11547–11583.
In particular, the nonzero RunningSpeed selects208 even though its exact value
is39, and speed0 preserves moving direction. These are source facts.

## Exact six-entry comparison

Every repair uses neutral6786, Left6787, neutral6788 and fresh A6790.
The matched repair adds Right6789. All other parent inputs remain unchanged.

| Entry | Earlier force | Facing/countersteer | Right6789 | Purpose |
| --- | --- | --- | --- | --- |
| base-coin | No | No | No | Unchanged E026 seed, including inherited Left6786 |
| old-best-repair | No | No | No | Reproduce existing X471.25 repair |
| late-right-control | No | No | Yes | Matched neither-factor control |
| force-only | Right6759 | No | Yes | Earlier force alone |
| facing-only | No | RB6766, LA6767–68, L6769 | Yes | Facing/countersteer alone |
| combined | Right6759 | RB6766, LA6767–68, L6769 | Yes | Predicted joint contact |

`generate.py` reconstructs all six complete histories in memory and checks their
unique hashes. It preserves A6761, the original two-frame jump A6767–6768, every
unlisted input, controller2, reset history, headers and the complete original
suffix after6791. There are six explicit entries (one no-op, five changed), two
automatic harness controls and two automatic observer controls. Observer replay
adds no input variations. No conditional trial or larger grid is authorized.

## Evidence, objective and stopping gate

The observer records51 RAM fields per frame, including exact X/fraction, force,
cached/current speed, facing/moving, RunningSpeed, collision bits, coin byte,
vertical state/forces, camera and destination. It restores full native states,
checks RAM/counter restoration and repeats the baseline trace/terminal RAM.
The wrapper requires33 existing control samples across51 fields to match:
base-coin6765–6791 and old-best-repair6786–6791. These are historical E026 data;
the old repair's input prefix matches through6791, not its different later suffix.

Primary local gate: the joint policy collects the coin before the first speed
reset, grounds at X>=472/Y176 on6789, then changes the fresh6790 head-contact
trajectory (upward speed is interrupted) compared with the matched controls.
Report all six exact outcomes even if the prediction fails. After-frame vertical
state is a diagnostic; a claimed instruction-level head contact needs independent
hook evidence in a separately defined original-start verification.

This short pilot cannot establish passage, useful camera offset, a correct warp,
or a time saving. If the contact survives, define and commit a finite continuation
before running it. Any later route gain must preserve the correct destination
through the complete pipe animation and beat current warp readiness7238 and
playable8-1 at7933. Full-run promotion requires original-start pinned FCEUX and
the calibrated displayed finish before17868. Stop this six-entry pilot at6791;
do not silently expand the controls, steering or horizon.

## Pilot reproduction and evidence checking

The first two commands below check the original frozen definition at commit
`4713df3`; use that checkout to repeat its original run. In the results checkout,
`python3 experiments/E041-coin-force-facing/catalog_pilot.py` checks the historical
pins against that commit, current executed dependencies and all saved results.

```sh
python3 experiments/E041-coin-force-facing/generate.py
python3 experiments/E041-coin-force-facing/check_definition.py
python3 scripts/try_inputs.py --movie experiments/E026-collision-discovery/candidates/priornone-j6767-h2-inherit.fm2 --config experiments/E041-coin-force-facing/config.json --out local/experiments/E041/pilot-001 --timeout 180
python3 experiments/E041-coin-force-facing/observe.py --run local/experiments/E041/pilot-001 --out local/experiments/E041/pilot-observed-001
```

Definition/source hashes are pinned before execution. Large logs and exported
trial movies stay in ignored `local/experiments/E041/`; selected evidence remains
with this experiment. Root owns git, generated progress and FCEUX. No timing gain
or new record is claimed by this definition.

## Bounded continuation, defined before execution

From the exact verified `candidates/combined.fm2`, branch after6790 and end6843.
This definition was committed at `96f1341` before execution. The three controls retain the inherited suffix,
with no edit, only Left6791, or only Left6792. The other192 entries are exactly:

`2 Left times × 2 first-A times × 2 A holds × 2 A periods × 3 releases × 2 release styles × 2 first-jump directions`.

The fixed choices are Left6791/6792; first A6796/6797; A hold1/2; period4/5;
release6803/6804/6807; immediate RB or one LR frame followed by RB; and A-only
versus Left+A on the first fresh jump. All grid rows6791–6843 start neutral.
Add the selected one-frame Left, then A pulses only before release, truncating
a hold at release. In the Left+A variant, add Left only on that first A frame.
Release applies RB through6843, optionally preceded by its single LR frame.
The complete prefix through6790 and suffix from6844 remain untouched.

There are **195 explicit entries and195 distinct complete movies**, plus two
harness and two observer controls. No conditional extension or recovery hop is
included. `continuation.py` reconstructs and pins every complete movie.

The first brick bump sets vertical speed0, unlike the later solid-bonk branch
that sets1. Its temporary tile35 is still solid to player collision. With the
earliest Left, source arithmetic predicts the next landing6795 and a fresh
jump6796;6797 and period5 guard the phase. Left delayed to6792 is predicted to
cost2px. Around6803, the predicted left probe X+2 reaches the next column, so
release6803/6804 brackets the resulting correction tradeoff;6807 permits another
cycle. These continuation predictions are not measured outcomes.

The continuation observer retains the E026 observer logic and adds the read-only
BlockBounceTimer byte `$0784`, totaling52 RAM fields. It checks the inherited
6791 sample against the pilot and all196 full terminal RAM states against the
harness, as well as full-state restoration and repeated-baseline controls. The
original pilot observer, source pins and verification evidence remain unchanged.

Score fresh-A acceptance, landings, ejection direction, passage, recovery speed
and camera separation together. At6843, E017 is X558.9375, camera426,
separation132.9375, speed40, groundedY112. Retain strict fractional Pareto gains
within comparable viable geometry and distinct useful contact states separately.
A positive state must earn a separately committed whole-route continuation;
this horizon alone cannot establish the correct warp or a time saving.

```sh
python3 experiments/E041-coin-force-facing/continuation.py
python3 experiments/E041-coin-force-facing/check_continuation.py
# Only after the frozen continuation is committed and root gives GO:
python3 scripts/try_inputs.py --movie experiments/E041-coin-force-facing/candidates/combined.fm2 --config experiments/E041-coin-force-facing/continuation-config.json --out local/experiments/E041/continuation-001 --timeout 180
python3 experiments/E041-coin-force-facing/continuation_observe.py --run local/experiments/E041/continuation-001 --out local/experiments/E041/continuation-observed-001
```

The frozen checker applies to the definition checkout at `96f1341`. After the
results update, `catalog_continuation.py` checks its historical README pin,
unchanged executable dependencies, exact195 histories and saved evidence.

## Continuation result: no gain within the defined histories

All195 continuation entries and their unchanged observations completed.
All196 full harness/observer terminal RAM pairs match, and the inherited6791
sample matches all51 pilot fields. The additional BlockBounceTimer watch confirms
the contact cadence. Total E041 input entries are201 across the two horizons;
unchanged observer and FCEUX replays do not add input variations.

The best policy uses Left6791, A6796 and6800, then RB6803. It lands6795 and6799,
reproduces the solid-tile bonks, and begins ordinary lower-passage acceleration
on6803. The left-probe boundary permits the release without another speed reset,
but facing1 then produces ordinary grounded acceleration.

| State at6843 | X | Camera | Separation | Speed | Geometry |
| --- | ---: | ---: | ---: | ---: | --- |
| E041 best progress | 529.5 | 402 | 127.5 | 38 | GroundedY176 |
| E041 largest separation | 524.375 | 393 | 131.375 | 34 | GroundedY176 |
| R000 | 534.625 | 402 | 132.625 | 40 | GroundedY176 |
| E017 | 558.9375 | 426 | 132.9375 | 40 | GroundedY112 |

All195 endpoints are groundedY176. None reaches full speed40 within the measured
continuation, and none improves E017's combined progress/separation/speed.
The best passage trails R000 by5.125px and E017 by29.4375px. Its exact complete
movie is retained as `candidates/lower-passage.fm2`, a native diagnostic witness.
That continuation has not been independently replayed in FCEUX or timed through
the warp/finish; the original-start verification above applies to the short
combined contact movie through6791.

We also checked whether the omitted threshold recovery hop could recover the
deficit. Across **all195 histories**,452 correct-room, normal-control grounded
samples in36 histories have cached absolute speed>=25. Actual speed equals cached
speed in every eligible sample;159 histories never reach this threshold. Granting
free instant speed40 after each eligible sample gives the optimistic bound
`X + 2.5 × (6843 − frame)`. Its maximum is536.625 from6829/X501.625/speed25,
still22.3125px short of E017. This grants away all hop/setup and collision costs.
It closes ordinary capped forward recovery from these observed states; it does
not bound different earlier acceleration histories, new displacement contacts,
or a later terrain route. No extra hop trials were added.

The verified force/facing coupling and first brick contact remain useful
mechanical evidence. The measured lower passage, solid-bonk cadence and bounded
negative continuation are preserved in `evidence/continuation-summary.json`,
`continuation-screening.csv`, `continuation-selected.csv` and
`threshold-hop-bound.csv`. E041 is **no_gain**: no earlier correct next section
or full-run saving was established, and no global impossibility is claimed.
