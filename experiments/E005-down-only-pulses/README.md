# E005 — Independent Down-only pipe-entry pulses

## Hypothesis and objective

Baseline: [R000](../../records/R000-happylee-baseline/README.md). The verified
[game code](../../docs/GAME_CODE.md) clears effective horizontal and vertical
inputs when Down plus a horizontal direction is held while grounded. A dedicated
Down-only pulse might enter the 8-4 turn-back pipe earlier than a Down overlay,
without tying its timing to the previous steering sequence.

The objective is the **correct underwater control-ready state**, baseline
**16,719**, with normal control on the next input frame. Use the E001 calibrated
world 7 / level 3 / mode 1 / task 3 / engine 8 / water area type 0 / AreaPointer
2 / EntrancePage 0 predicate. Earlier Down or pipe contact alone is not a save.
We measure actual arrival; distance to any earlier transition gate is unknown.

This revisits E002 with a concrete source-code reason. Its broad overlay
preserved movement inputs, while E003 tied Down to the end of LR. Neither
isolated a grid of independently timed Down-only windows on this original approach.

## Search definition

- Original R000 FM2 and pinned nesl/QuickNES/ROM from [setup](../../docs/SETUP.md).
  `generate.py` enforces the reference movie hash. Shared harness remains unchanged.
- Branch after **16,530**, before the last approach hop; evaluate through **16,800**.
  Original steering and A/B inputs outside the tested pulse remain unchanged.
- Start **16,540–16,560**, length **1–21** frames: **441 pulse combinations**.
  This starts after the original return-hop A hold ends at 16,539.
- First remove the original Down at **16,549**, then insert the selected pulse.
  The last possible edited frame is 16,580. No frame insertion/deletion.
- **Down-only:** the complete pad mask is `..D.....` during the pulse.
- **Overlay:** add Down to the original mask during the same pulse window.
- Each arm adds a `noop` control and `no-down` control (remove 16,549 without
  inserting another pulse): **443 entries per arm, 886 total**.
- Start 16,549 / length 1 exactly reproduces R000. Overlay 16,540 / length 21
  exactly reproduces E002's retained wide-Down control. Assert both byte identities.
- Controller 2 and reset remain unchanged. Simultaneous directions are allowed;
  this experiment varies masks intentionally rather than restricting the category.

The matched arms can show practical input differences, but Down-only also
removes B at 16,548. A difference is not by itself proof of directional-filter
causality. Valid pipe entry additionally requires foot-tile alignment. The
existing timing trace does not log the grounded flag or routine-local foot
samples; distinguish measured outcomes from source-based explanations.

Commit the definition before searching. Use new output/config paths when rerunning:

```sh
python3 experiments/E005-down-only-pulses/generate.py \
  --arm down-only --out local/experiments/E005/down-only-001.json
python3 scripts/try_inputs.py \
  --config local/experiments/E005/down-only-001.json \
  --out local/experiments/E005/down-only-001
python3 experiments/E005-down-only-pulses/generate.py \
  --arm overlay --out local/experiments/E005/overlay-001.json
python3 scripts/try_inputs.py \
  --config local/experiments/E005/overlay-001.json \
  --out local/experiments/E005/overlay-001
```

Preserve compact observations and selected FM2s here, bulk evidence under ignored
`local/experiments/E005/`. Validate the earliest changed Down-only case and a useful
matched/control case in pinned FCEUX from the original start. Sectional gains
still need downstream alignment and complete-run timing checks before promotion.

## Results and conclusion

Planned; no trials yet. Record measured outcomes and bounded conclusions here.
