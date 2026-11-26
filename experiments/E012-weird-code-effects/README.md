# E012 — Unusual code effects from controller inputs

**Completed: reproduced Minus World and persistent direction-state failures.**
No earlier valid room arrival or full-run improvement. All changes are ordinary
unrestricted controller inputs; no game RAM, ROM, or shared harness changes.
The wrong warp is a known glitch, not a new discovery.

## 1. A wrong selector turns a blank table entry into a destination

The [E011 clip/return experiment](../E011-exit-warp-setup/README.md) found17 parameter
entries that leave `WarpZoneControl=1` rather than installing the intended4.
The selected example changes the earlier A hold19→20, shortens the return A
hold6→4, and presses Down at3767 instead of3766. The camera stops at2814, two
pixels before the baseline's correct selector threshold2816.

`HandlePipeEntry` takes `(WarpZoneControl & 3) * 4`, adds the pipe choice derived
from Mario's low X, and indexes `WarpZoneNumbers`. With control1 and the left
pipe it reads `$24` (36), then decrements it to world index35. That value is a
blank in the warp-number display table, but is consumed as a world number.
This is the source's documented Minus World mechanism:
[pinned table](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L1104),
[pipe handler](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L11497).

E012 independently replayed baseline, this movie, and E011's repaired selector
route against two explicit destination targets with the unchanged harness.

| Movie | Correct4-1 ready | Wrong world35 ready |
| --- | ---: | ---: |
| Baseline | 3981 | No match by4100 |
| Minus World example | No match by4100 | **4014** |
| Repaired selector route | 3981 | No match by4100 |

A full-start pinned **FCEUX** replay confirms world35, level0, underwater area0,
area pointer1, entrance0, normal control at4014. Frame4100 was viewed and displays
**WORLD -1**. The screenshot remains local at
`local/experiments/E012/fceux-minus-001/frame-4100.png`; its hash and the exact
movie/tool/trace provenance are committed in
[evidence/validation-minus-world.json](evidence/validation-minus-world.json).
The altered route is not a valid faster completion of the intended warps route.

## 2. Invalid direction combinations can persist and block a pipe

The side-pipe collision path requires grounded state and **FacingDir exactly1**.
Ground/water movement can retain raw Left+Right as FacingDir3; a later grounded
skid can also copy that value into MovingDir. Grounded Down+horizontal input
instead clears the filtered directional bits. These code paths interact rather
than treating contradictory directions as a simple cancellation.

The baseline already has FacingDir3 for14 samples in the100-frame underwater
observation window. Some perturbations retain it for **all100 samples**, and143
explicit underwater trial entries also show MovingDir3, for up to84 samples.
These are malformed directional states relative to the ordinary1/2 encoding,
not arbitrary memory corruption or newly discovered states.

The retained `lr-stuck.fm2` holds Left+Right for16 frames starting17415, replacing
the baseline's entry-facing correction. It remains near X1074.375 while the
baseline enters the pipe at17415, X1076.3125. Original later inputs eventually
move it to **X1089.8125, Y80**, still in normal engine8 rather than a pipe routine.
FCEUX confirms that position persists at17868,18000 and19000 with no axe/ending.
This is a failed collision/entry state, not a speedup or proof of a reusable clip.

A recovery control adds one Right input at17431. It still has no final-room match
by18000. A single Right input was insufficient to restore successful entry in that case;
we did not isolate the remaining cause or claim that it universally cannot recover.
[evidence/lr-checkpoints.csv](evidence/lr-checkpoints.csv) retains native facing/
moving data; [FCEUX validation](evidence/validation-lr-stuck.json) independently
checks position, engine and failure to complete. The existing timing tool does
not log facing; those fields are explicitly native observations.

## 3. Try the side-pipe timer exception

`PlyrPipe` skips refreshing `ChangeAreaTimer` when integer X has low nibble0.
We tested whether a different contact alignment could reach that condition on
the **first entry frame**, potentially avoiding ordinary entry delay. The same
64-mask probes cover facing suppression, jump phase and simultaneous directions.

| Window | Explicit entries | Successful next-room matches | Earliest / baseline | First-entry X low nibbles |
| --- | ---: | ---: | --- | --- |
| 1-1 coin-room side pipe | 1794 | 866 | 1048 /1048 | 3,4,5 |
| 8-4 underwater side pipe | 1794 | 730 | 17589 /17589 | 3,4 |

No observed first-entry sample has nibble0. First-entry timers remain160 in1-1
and52 in8-4. A later source audit corrects the original explanation of later
animation frames: `PlayerBGCollision` exits for engine<4, so sideways-entry
engine2 cannot revisit `PlyrPipe` to refresh or skip refreshing that timer.
The low-nibble0 exception concerns the initial entry setup. The observed
after-frame states remain unchanged; this probe did not record instruction hooks.
No sampled absolute horizontal speed exceeds raw40 on land or24 underwater.
These bounded observations do not prove other contact setups impossible.

## Bounds, controls and evidence

Plan committed before trials at `d7c35d8`; parent R000,17,868-frame benchmark.
The first probe enumerates all64 combinations of R/L/D/U/B/A, keeping Start and
Select released so pause/menu effects do not dominate. Hold lengths1,2,4,16 at
seven start frames spaced by2:752–764 in1-1,17403–17415 in8-4. There are3584
non-control tuples plus four no-ops, split into four897-entry batches. Horizons
are1120 and17680, with destination/control-state targets.

Two destination-control batches add six entries; the facing-recovery batch adds
three. **Total:3597 explicit trial entries,3542 distinct movie hashes**, plus the
seven automatic harness baselines. Inputs borrowed from E011 are counted here
as cross-checks, not additional independent discoveries.

`effects.lua` is an experiment-local read-only observer of those existing jobs.
It checks savestate restoration and repeated baseline, then measures100 frames
after each branch. X extrema stop at first entry to avoid counting area resets;
final X remains a coordinate, not an interpretable cross-room displacement.
Initial diagnostic output under `effects/` included reset-contaminated extrema;
`effects-002/` is the corrected authoritative output. No inputs were reselected
using that erroneous statistic. These observation passes are not extra variations.

All seven harness restore/no-op controls passed; all four corrected effect
probes also passed. [Run summary](evidence/run-summary.json) retains exact hashes,
counts, targets and output paths. [Screening](evidence/screening.csv) retains all
compact trial outcomes; full movies/logs remain ignored under
`local/experiments/E012/`. Selected movies, both weird behavior and repaired
control, live in `candidates/`. `results.csv` leaves incomparable timing savings
empty. The effect size is a changed destination/state, not saved TAS frames.

## Reproduce

Use fresh output names. For each window `one` and `water`, and part0/1:

```sh
python3 experiments/E012-weird-code-effects/generate.py --window one --part 0 --out local/experiments/E012/repro-one-0.json
python3 scripts/try_inputs.py --config local/experiments/E012/repro-one-0.json --out local/experiments/E012/repro-one-0 --timeout 240
python3 experiments/E012-weird-code-effects/effects.py --run local/experiments/E012/repro-one-0 --out local/experiments/E012/repro-effects-one-0
```

Then the selected behavior controls and FCEUX reproduction:

```sh
python3 experiments/E012-weird-code-effects/warp_controls.py --destination minus --out local/experiments/E012/repro-minus.json
python3 scripts/try_inputs.py --config local/experiments/E012/repro-minus.json --out local/experiments/E012/repro-minus
python3 experiments/E012-weird-code-effects/warp_controls.py --destination correct --out local/experiments/E012/repro-correct.json
python3 scripts/try_inputs.py --config local/experiments/E012/repro-correct.json --out local/experiments/E012/repro-correct
python3 scripts/try_inputs.py --config experiments/E012-weird-code-effects/facing-recovery.json --out local/experiments/E012/repro-facing
python3 experiments/E012-weird-code-effects/inspect_fceux.py --out local/experiments/E012/repro-fceux-minus
python3 scripts/measure_timing.py --movie experiments/E012-weird-code-effects/candidates/lr-stuck.fm2 --out local/experiments/E012/repro-fceux-stuck --limit 19000
```

The native facing trace reuses E010's read-only probe with `--start 17400 --end 18000`, the selected LR movie, and a fresh output.
It is an experiment-specific observation dependency, not a shared harness change.

The useful general lesson is to test exact code predicates, preserve setup state,
and verify the eventual destination. Contradictory inputs can create unusual
states, but neither strangeness nor local X progress is a completion improvement.
