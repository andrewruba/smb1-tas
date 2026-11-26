# E041 — Couple free force preparation with right-facing countersteering

## Definition before trials

Six fixed controller-input entries, branch after6758 through6791, from the
complete E026 `priornone-j6767-h2-inherit.fm2`. No E041 gameplay has run.
Root reviews and commits the definition before GO. The unchanged bounded input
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

## Reproduction after root review, commit and GO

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
