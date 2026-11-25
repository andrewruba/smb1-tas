# One extra earlier-cannon cooldown tick

Plan recorded before trials. Parent R000; shared harness and emulator remain unchanged.
This arm owns only this folder and ignored `local/experiments/E015/cooldown*` outputs.
No state or ROM writes are permitted; all candidates are controller movies.

## Source and observed opportunity

`ProcessCannons` (`prg.asm:5665–5691`) samples a cannon only through a free enemy
slot0–2. A positive timer decrements; zero resets to14 and allocates a Bill.
`SetupCannon` (`3693–3709`) replaces position fields without resetting the timer.
Thus cannon record1 atX2800 inherits an earlier timer history.

Baseline read-only trace `local/experiments/E010/baseline-probe-001/trace.csv`
shows record1 timer7→6 on12053, exactly when slot0's piranha becomes free.
MarioX2673.9375 / camera2561 follows camera2559 on12052. The piranha offscreen
bound uses carry-sensitive page arithmetic (`prg.asm:10167–10215`). Hypothesis:
a small temporary brake retaining camera≤2559 on12053 keeps slot0 occupied for
that selection and leaves one extra record1 timer tick. This is a hypothesis
until input-only replay confirms the slot and timer transition.

Baseline record1 later drains3→2/1/0 on12133/12137/12140 and allocates12148.
One additional tick could defer its allocation, allowing another lower-cannon
sample before slot2 becomes occupied. Earlier allocation alone is insufficient:
we require an accepted rightward lower Bill, a viable continuation, and eventually
comparable next-level timing. No full-run gain will be inferred from RAM alone.

## Initial bounds

Two prefixes: R000 and retained `speed/candidates/early-chain-landing.fm2`.
Branch12030, horizon12105. Replace horizontal steering withRB from12040 through
the horizon, then apply Left orLeft+B from12040–12052 for1–8 frames while retaining
A. This is2×13×8×2=416 tuples, plus two prefix/RB controls and one R000 no-op:
**419 explicit entries**. Screen for normal engine, timer1=4 rather than3,
small X deficit, and recovered speed. Probe promising transitions before defining
bounded later-jump repairs. The timer history is a retained setup result even if
an inherited later jump initially fails.

## Result: local control works, later spawn cancels it

Completed **419 entries /419 distinct controller movies**, with baseline replay
restoration passing. Two read-only probes examine the new movies; the existing
R000 probe supplies the comparable baseline. No additional search was run after
identifying the exact cancellation. The finalized `speed/` arm was unchanged.

Retained `candidates/transient-extra-tick.fm2` has SHA-256
`686a69e0c13c9d24528efb6758b04b632fa6c95f01b0141beaa27102d7005f4c`.
It uses the earlier-chain prefix, Left12040–12046, and RB otherwise through12105,
preserving the seed's A inputs. It recovers raw speed40 and has a2.25-pixel X
shortfall. This movie is a setup diagnostic; its original later jump sequence
stalls at the stairs and is not a completed run.

| Event | R000 | Retained small brake |
| --- | --- | --- |
| Piranha0 erased |12053|12054|
| Record1 timer after12053 |6|7|
| Koopa2 demotion |12059, right|12059, right|
| Record1 timer after12090 |3|4|
| Goomba1 loads |12098|12099|
| Slot1 on12098 |occupied by Goomba1|free; selects record1|
| Record1 timer after12098 |3|3|
| Koopa2 slot clears |12131|12131|
| Record1 drains to zero |12140|12140|
| Record1 Bill allocates |12148|12148|

At the12105 screen, **307 explicit entries have timer1=3 and112 have timer1=2**;
none retains4. The automatic baseline row is additional and excluded from those
counts. The larger brake probe independently shows the same cancellation.

The camera coupling explains the narrow failure. Delaying the page crossing on
12053 requires camera≤2559, equivalent on this ordinary scrolling route to an X
shortfall greater than1.9375 pixels. Goomba1's X2976 spawn uses the rounded extended
right boundary (`CheckRightBounds`,6878–6942): camera must reach2673. R000 reaches
camera2674 on12098, so retaining that spawn frame permits at most1.4375 pixels of
X shortfall. An unchanged maximum-speed continuation cannot recover the gap
between those conditions. This is a constraint on this tested brake-and-resume
route, not a proof against different earlier enemy/camera histories.

The rightward Bill gate was also checked directly. `PlayerEnemyDiff`11893–11900
uses integer positions, leaving carry clear when Mario is right of the cannon.
The subsequent `ADC #$28` in `BulletBillHandler`5745–5751 rejects a40-pixel gap
and accepts41. Therefore a newly allocated Bill atX3056 requires
**floor(MarioX)≥3097 when choosing direction**; subpixels do not relax that gate.
The retained2.25-pixel shortfall would still meet it on12224 if a suitable Bill
could be produced. No such earlier rightward allocation was demonstrated here.

## Checked transient blocker

A Bill occupying slot1 through cannon processing12098 would suppress the extra
record1 decrement: `Chk_BB`5710–5720 can erase the Bill and move to the next slot
without reconsidering that slot's RNG selection in the same frame. However:

- Slot1 selection12096 is7, rejected by `CMP #$06`.
- Selection12097 is record3 at the old cannonX1680. Its timer is6 before the call,
  and5 afterward, in both new probes. It cannot allocate a Bill on that call.
- Making that exact blocker requires six additional earlier record3 decrements.
  Every tested endpoint still has record3 timer5; this brake does not supply them.
- The larger-brake probe allocates a transient record0 Bill12099 and erases it
  12100, confirming the mechanism but arriving after the cancellation.

No concrete controller change within these retained prefixes was found to supply
those six decrements. An earlier enemy-history search would be a new hypothesis;
no broad grid was launched merely to exhaust the allowed trial budget.

## Audit and reproduction

`screening.csv` stores all419 entries plus the automatic baseline with endpoint
RAM/movie hashes. `timing-checkpoints.csv` stores the decisive camera, enemy-slot,
RNG-selection, and timer states. `run-summary.json` pins the source, run, two new
probes, existing baseline probe, scripts, retained movie, and compact outputs.
`audit.py` verifies restoration and trace hashes when rebuilding those files.

```sh
python3 experiments/E015-bill-route-rebuild/cooldown/generate.py --out local/experiments/E015/cooldown-repro.json
python3 scripts/try_inputs.py --config local/experiments/E015/cooldown-repro.json --out local/experiments/E015/cooldown-repro --timeout 240
python3 experiments/E015-bill-route-rebuild/cooldown/audit.py
```

The audit command uses the original named local outputs. No shared harness,
ROM, or emulator file was edited. No FCEUX or full-run improvement is claimed.
