# E048 observer v2 — calibrate completed frames before observing phase

Defined before execution. This directory repairs observer accounting only; it
does not change the three movies, game state or emulator. Root owns commits,
authorization and serialized FCEUX launches. This README is mutable outcome
documentation; `plan.json` and the runtime/evidence pins are the frozen contract.

## Completed execution

The calibration and all three observations passed from clean commit `06cdee5`.
The first yield returned at frame zero; 24186 total yields produced 24182
completed frames. Recorded totals are 485 full RAM snapshots, 335 hook rows,
9215 matching archived values and 96 full-RAM startup comparison pairs. All
observed before/hook counters match their enclosing after-frame counters.
Initialization spans two frames and is correctly attributed per hook.
See the parent [results](../RESULTS.md) and offline `../catalog.py --check`.

## Failure and evidence boundary

The original E048 observer assumed each `frameadvance()` return completed one
movie frame. Its first attempt failed the post-advance assertion, then the
after-callback assertion. FCEUX remained open until the launcher's 180-second
timeout. The preserved `local/experiments/E048/r000-001/` has no valid snapshots
or hooks. The actual amount emulated after the error is unknown: this is not
a completed 8050-frame observation and not proof of zero emulation.

[TIMING.md](../../../docs/TIMING.md) already warns that Lua runs at script load
and a yield can return at frame 0. The trusted E001/E044 observers use the
actual counter in after-frame callbacks. Its pinned upstream references are
`movie.cpp:1259`, `fceu.cpp:877` and `lua-engine.cpp:3271` at commit
`c40fcf6319cf5e03cf39e4295e553045e695c22c`. No fresh local C++ source was
available; the exact raw startup offset is not inferred from the failed log.
V2 measures callback ownership and raw counters against retained observations.

## Two separate execution stages

1. Replay unchanged R000 from its original start through **32 completed
   after-frame callbacks**. Retain full RAM on frames 1–32 and compare all
   19 existing E001 timing fields: 608 values. Record the raw yield/callback
   sequence and any initialization hooks reached in that window. This is the
   calibration; it must pass before the longer observations are launched.
2. Replay the same three unchanged movies through **8050 completed frames
   each**. Retain frames 1–32 and 7932–8050: 151 full RAM snapshots per movie.
   The startup RAM must exactly match the passed calibration, and all 2869
   mapped archived values per movie must agree with that movie's old trace.
   Retain the original seven read-only hook sites: initialization at
   7650–7800 and collision/stomp/bounce at 8020–8040.

The maximum successful allocation is four observations, **24182 completed
frames and 485 full RAM snapshots**, with zero new input histories. Calibration
failure prevents stage 2. Neither stage authorizes a retry or additional input
family. The original observer and its failed files remain unchanged.

## Counting, hook ownership and failure handling

Completed frame numbers come only from `emu.registerafter` and must form
1–32 or 1–8050 exactly. Each positive after callback must close one preceding
before callback. A distinct ordinal owns that pair and its instruction hooks.
The after callback supplies the canonical hook frame; raw before/hook/after
counters are retained, and their offsets are reported without a fixed-offset
assumption. Hooks are not assigned a frame from a Lua loop index.

`sequence.csv` records calls, returns, before/after callbacks and selected
hooks in order, with raw counter, owner and yield-call count. Lua yields have
their own bound: at most limit+8, with at most two initial frame-0 after
callbacks. Each run permits at most 2048 selected hook events and
6×limit+2048 diagnostic rows. These are failure guards, not search pruning.

The worker never changes controller inputs while the FM2 is playing. Its neutral
tail is restricted to after row 17868 and is unreachable at either horizon.
Movie hashes, reset commands, identical startup rows 1–32 and identical complete
rows 7933–17868 are checked. All original source/ROM/runtime pins remain fixed.

Non-yielding callbacks have protected error handling: flush the diagnostics,
unregister callbacks/hooks, write `failure.txt` and request emulator exit. The
yielding main coroutine is not enclosed in `pcall` because FCEUX embeds Lua 5.1.
The launcher also watches for Lua-error output/failure files and terminates the
process promptly, with a 180-second ceiling and bounded termination wait. A
failed run has unverified completed-frame accounting; it is never reported as
a successful calibration or a completed fixed-horizon observation.

The calibration report and its output hashes are revalidated before every
longer launch. Full observations must reproduce correct 8-1 control at 7933.
No validation asserts the predicted collision at 8026 versus 8027. That is the
question to answer from the actual hook chain and RAM. No full-run saving or
full-machine equivalence follows from this observation.

## Commands after review, commit and authorization

```sh
python3 experiments/E048-tied-entry-phase/observer-v2/check_definition.py
python3 experiments/E048-tied-entry-phase/observer-v2/observe.py --check
python3 experiments/E048-tied-entry-phase/observer-v2/observe.py --calibrate --out local/experiments/E048/calibration-v2-001
# Only after that calibration passes and root releases stage 2:
python3 experiments/E048-tied-entry-phase/observer-v2/observe.py --movie r000 --calibration local/experiments/E048/calibration-v2-001 --out local/experiments/E048/r000-v2-001
python3 experiments/E048-tied-entry-phase/observer-v2/observe.py --movie failed-splice --calibration local/experiments/E048/calibration-v2-001 --out local/experiments/E048/failed-splice-v2-001
python3 experiments/E048-tied-entry-phase/observer-v2/observe.py --movie verified-suffix --calibration local/experiments/E048/calibration-v2-001 --out local/experiments/E048/verified-suffix-v2-001
```

All outputs are fresh ignored directories. `run.json` records source commit and
dirty status, exact runtime/movie/script hashes, calibration provenance,
completed frames separately from yield calls, raw offset sets and all output
hashes. `trace.csv`, `hooks.csv` and `sequence.csv` preserve the observations.
