# E048 — observe collision phase after a tied 8-1 entry

**Completed observation:** [results](RESULTS.md) confirm that clearing the internal
counter nine frames earlier changes the first Buzzy Beetle stomp from 8027 to
8026, despite tied 8-1 control. No horizontal lead is gained; the measured
player/camera fields reconverge at 8043. The calibrated observer records 485
full RAM snapshots with 9215 archived values matching. No new input histories
or timing gain. The original failed observer remains preserved below.

This is a defined observational experiment, not an input search. Replay exactly
three existing complete movies from their original starts in pinned FCEUX:
R000, E042's failed R000-suffix splice, and E042's verified local-warp-suffix tie.
No inputs are changed. The first launch failed in the observer before collecting
the planned snapshots; see the preserved failure below. Root owns review,
the definition commit, authorization and serialized launches.
This README and `experiment.json` are mutable outcome documents; the frozen
execution contract is `plan.json`, and outcome edits do not change its pins.

## First observer failure — no collision measurements

The original R000 launch from clean commit `0746b67` failed its post-advance
counter assertion, followed by its callback-alignment assertion. Its CSVs contain
headers only; neither the initialization nor collision window was measured.
The launcher timed out after 180 seconds and terminated its child process.
`local/experiments/E048/r000-001/` preserves the failed manifest and log. The other
two original launches were not attempted.

The worker incorrectly equated Lua `frameadvance()` returns with completed game
frames. [The calibrated timing notes](../../docs/TIMING.md) already document the
possible initial frame-0 return. The original worker, plan and definition pins
remain unchanged. A separately defined observer revision must first measure
startup/callback alignment, then validate snapshots against the archived traces.
No gameplay result or timing saving follows from this failed instrumentation.

The separately pinned [observer v2](observer-v2/README.md) begins with a 32-frame
unchanged startup calibration. Only a passing calibration permits its three
8050-frame observations. Frames come from paired callbacks; Lua yield counts
are diagnostic. Each full observation also repeats the 32 startup snapshots,
for 485 full-RAM snapshots and 24,182 completed movie frames across the four runs.
The original contract below is preserved as history, not the current launcher.

## Question and existing evidence

All three movies reach correct 8-1 control at 7933. Their complete FM2 input
rows, including commands and controller 2, are identical from 7933 through the
original end at 17868. The failed splice first differs in recorded Y at 8027:
165 versus 173 for R000/the verified suffix. Earlier timing traces show matching
movement through 8026 but do not contain full RAM or enemy-collision hooks.

Existing native E017 full RAM at 8000 distinguishes local and nine-frame-retimed
warp continuations: internal `FrameCounter` (`$0009`) is 227 versus 236, while
the seven RNG bytes, interval phase 18 and enemy 0's position/fraction/state
agree. All twelve E042 pipe ties match the retimed terminal RAM exactly. These
are snapshots at **8000**, not at the earlier 7933 target. The E017 probes that
agreed in 104 fields at 7933 omitted the internal counter.

Source facts: `InitializeArea` clears low RAM, including `$0009`
(`prg.asm:2135–2137`, `InitializeMemory:2254–2272`). `PlayerEnemyCollision`
reads this counter and skips odd values (`10472–10475`). Normal updates increment
it independently of interval-timer eligibility (`140–141`). This suggests the
failed splice may test the first collision at 8026 instead of 8027. That is a
prediction to calibrate with actual hooks, not an asserted result or a timing
gain. Equal RNG/interval values do not imply equal collision phase.

## Original observation bounds

- Three unchanged movies; 8050 frame advances each, **24150 total**. No resets
  beyond each movie's original command row and no branch-state injection.
- Full 2048-byte RAM after every frame 7932–8050: 119 snapshots per movie,
  **357 total**, including the tied control and first divergence.
- Read-only instruction hooks on frames 8020–8040: collision entry, passage
  beyond the parity branch, stomp entry, and before/after the bounce-speed write.
- Read-only `InitializeArea` before/after-clear hooks on frames 7650–7800
  capture the earlier loading phase. Hook snapshots also contain full RAM.
- No continuation or conditional additional replay is authorized. Runtime timeout
  is 180 seconds per process; a failure remains in its fresh output directory.

The bounded input harness is unnecessary here: there are no edits or branches,
and canonical original-start FCEUX instruction hooks are the question. The
launcher follows the established E044/measurement pattern, with NTSC and the
original PPU, a fresh per-run configuration and the exact pinned movie.

## Original alignment checks (superseded)

The worker requires emulator counter zero at startup. It owns a numbered
`frameadvance` loop and checks both before/after counters, all 8050 after-frame
callbacks, and the 119 consecutive retained snapshots. During the movie the
worker never writes either controller. The explicit neutral tail is allowed
only beyond the pinned 17868 input rows and is unreachable before 8050.

Hook rows contain both the owned advance frame and the raw emulator counter.
The checker records their observed offset, requiring one consistent offset of
0 or -1; it does not assume the hook's counter convention. After-frame rows
must align exactly with the owned advance. Hook order, slot index, full RAM and
CPU A/X/Y/P allow a stomp to be connected to its collision and velocity write.
Stomp presence or the predicted 8026/8027 timing is not a pass condition.

Each replay must reproduce its own archived FCEUX timing trace on all 119
retained frames across the 19 directly mapped fields and must first satisfy the
correct 8-1 predicate at 7933 within the window. These are separate per-movie
controls, not an assumption that their complete RAM is equal. Definition checks
pin all three movies, runtime, ROM, source/listing, scripts and evidence; verify
seven hook opcodes in the ROM/listing; and prove the complete common suffix.

Compare observed player, enemy, internal-counter, RNG, timer and room bytes at
7933, 8000 and the first collision. Preserve every differing byte. Full RAM
agreement is not full-machine equivalence, and no RAM-equivalence pruning is
introduced. This short observation neither measures a full finish nor awards a
record. Any new controller repair requires a separate finite definition.

## Original commands (superseded; use observer v2)

```sh
python3 experiments/E048-tied-entry-phase/check_definition.py
python3 experiments/E048-tied-entry-phase/observe.py --check
python3 experiments/E048-tied-entry-phase/observe.py --movie r000 --out local/experiments/E048/r000-001
python3 experiments/E048-tied-entry-phase/observe.py --movie failed-splice --out local/experiments/E048/failed-splice-001
python3 experiments/E048-tied-entry-phase/observe.py --movie verified-suffix --out local/experiments/E048/verified-suffix-001
```

Outputs are local-only: `trace.csv`, `hooks.csv`, `complete.json`, `run.log` and
`run.json` with actual source commit/dirty state, hashes, settings, command,
counts, alignment and status. Existing output directories cannot be reused.
This definition retains no savestates and modifies no shared runtime or movie.
