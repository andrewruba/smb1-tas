# Try bounded input ideas

`scripts/try_inputs.py` runs a small batch in the native headless nesl emulator.
It replays a movie prefix once, saves the branch state, checks baseline replay
after restoring it, then evaluates each explicit input variation to the same
horizon. This is an exploration tool; use the completed [E001 calibration](TIMING.md)
and full FCEUX verification before claiming a record improvement.

## Quick check

From the repository root, with the [local tools and assets](SETUP.md) installed:

```sh
python3 scripts/try_inputs.py \
  --config templates/experiment/search.json \
  --out local/harness-smoke-001
```

The example exercises the harness; it is not a research finding or a known save.
Choose a new output directory for each invocation: existing directories are
rejected. Optional `--movie`, `--rom`, and `--runner` arguments override the
default local paths; `--timeout` sets the process limit in seconds (default 60).

For research, copy the config into an allocated `experiments/E###-problem/`,
state the hypothesis and setup/payoff horizon, and write outputs under
`local/experiments/E###/run-001`. Follow the [iteration workflow](WORKFLOW.md).

## Configure a batch

- `branch_frame` is the number of **FM2 input rows already consumed**. Rows are
  numbered from 1; the first editable row is `branch_frame + 1`.
- `end_frame` is the inclusive evaluation horizon. Every trial runs to it, even
  after reaching a target. After the movie ends, both controllers are neutral.
- `trials` lists named variations. An empty `edits` list is a no-op control.
  Each edit supplies `frame`, `length`, and an eight-character `buttons` string
  in **R L D U T S B A** order (`T` = Start, `S` = Select). A dot releases that
  button. `RL....B.` holds Left, Right, and B for the edit's duration.
- Edits replace the **entire controller 1 mask**, not just the named buttons.
  Controller 2, reset commands, and all other movie rows are preserved. Edits
  must lie after the branch, within the horizon and existing movie rows, and
  must not overlap. There is no insertion/deletion or automatic search policy.
- Simultaneous directions are allowed: this project targets unrestricted TAS.
  Both controllers are explicitly assigned every emulated frame.
- Branch after reset settling: at least two input rows after the last reset
  command. Reset/power commands in the evaluated suffix are rejected because
  nesl's reset bookkeeping is not part of its savestate.

An optional `target` object maps RAM addresses, such as `"0x075c"`, to byte
values. All conditions must match together. The harness records the first
match after frame advance and rejects a target already true at the branch.
Addresses are restricted to NES internal RAM. Define enough conditions to
identify the intended destination and control state; a level number alone is
not a calibrated next-playable-section event.

`target_frames_earlier` compares that first match with the baseline; a blank
means no comparison is available. It is a diagnostic, **not certified frames
saved**. Earlier flag contact can still wait for the same frame-rule boundary.
Keep the horizon long enough for wrong-warp setup, transitions, and later payoff.
See [frame rules and scoring](FRAME_RULES.md). The [timing reference](TIMING.md)
provides a calibrated target for the 8-4 underwater arrival.

## Inspect and keep useful results

The output directory contains `results.csv`, `run.json` with input/tool hashes
and run status, the emulator log, the generated `job.lua`, raw observations,
and a complete FM2 under `candidates/` for every explicit trial. The baseline
is included in results. All variations are retained; the harness does not
discard slower states that might enable a later save.

End-state RAM snapshots/hashes cover only 2 KiB of RAM. They help compare
branches but are not full savestates or proof of cross-emulator equivalence.
The baseline replay check also does not establish the timing endpoint.

Copy selected FM2s and compact conclusions into the experiment, summarize
measured gains in its own `results.csv`, and update its metadata. Keep generated
bulk output local. Replay promising full movies from the original start in
FCEUX and validate timing before promotion. Small Python scripts can generate
larger explicit trial lists when a hypothesis needs a bounded parameter sweep.
