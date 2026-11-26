# E051 — canonical donor wait diagnostic

Definition only. Root commits this definition and runs the unchanged control
before the three fixed variants. No gameplay has run under this definition.
This is a reachability fixture for castle-slot pressure, not a speed candidate.

The original movie is by [Mars608 and HappyLee](https://tasvideos.org/10180S),
published as [6972M](https://tasvideos.org/6972M). Its exact attributed FM2 and
provenance are retained under `experiments/E043-screen-edge-ending/source/`.
It is a walkathon donor, not an NTSC-warps record. Its original emulator header
and disconnected second-controller representation remain unchanged.

## Four immutable histories

Use all24,429 original rows, preserving every header, command and original input
byte. Immediately after original row7469, insert exactly0,384,512 or640 copies
of `|0|........|||`. These inserted rows have neutral P1, command0 and empty P2;
all later original rows shift intact. The wait0 movie is byte-identical to the
donor. `plan.json` freezes all four whole-movie hashes and lengths. The generator
prints hashes without writing movies; the driver writes the selected complete
movie only into its fresh local output directory.

Each movie replays from its original start in pinned FCEUX2.8.0, NTSC/original
PPU, through actual completed frame9400. Total allocation: four replays,
37,600 completed frames, three changed histories. Neutral waiting can still be
hit, killed or displaced; it is not a promise of stationary or safe Mario.
Continue the fixed history to9400 and retain its states. There are no adaptive
inputs, extra retries, native adapter, resets, savestate loads or RAM writes.

## Observer and controls

The minimal Lua observer derives completed frames from paired before/after
callbacks and `emu.framecount`, following the calibrated E048 observer-v2.
Coroutine yields are recorded separately; the known first yield can return
frame0. No fixed callback-counter offset is assumed. The worker permits at most
9408 yields and two bootstrap after-callbacks, then requires exactly9400
consecutive positive after-frames. It installs no execution hooks and makes no
controller writes; all gameplay input comes from FCEUX movie playback.

Record all2048 RAM bytes after frames1–32 and7300–9400 inclusive:2133 snapshots
per run,8532 total. These preserve enemy occupancy, timers, parser state, death,
flag/ending state and all other RAM even if the hypothesized event fails.
The trace is diagnostic state evidence, not an executed instruction-hook proof.

- Wait0 must match archived E043 donor RAM on **all2133 sampled frames**.
- Each changed movie must match archived RAM on **all202 sampled prefix frames**
  through7469, before any inserted input can run.
- Every snapshot must have a matching before/after owner. The checker verifies
  exact movie bytes, reference hashes, consecutive counts and final frame9400.
- A runtime, alignment, hash or reference mismatch fails the run; preserve all
  output and stop the pilot. An in-game death remains a legitimate observed
  result, not a reason to repair the inputs or select another wait.

The full allocation compares2739 historical RAM pairs (5,609,472 byte values).
No predicted five-slot state, overwrite or finishing time is asserted as a
success requirement. A promising state would require a separately defined
follow-up, correct section scoring and original-start full-finish verification.

## Commands and output

Offline checks generate no movie files and launch no emulator:

```sh
python3 experiments/E051-castle-star-slot-overwrite/donor-wait-pilot/generate.py
python3 experiments/E051-castle-star-slot-overwrite/donor-wait-pilot/check_definition.py
python3 experiments/E051-castle-star-slot-overwrite/donor-wait-pilot/observe.py --check
```

After root's definition commit, run from a clean tree, serially, with fresh
output directories. Wait0 must pass before any changed wait is launched:

```sh
python3 experiments/E051-castle-star-slot-overwrite/donor-wait-pilot/observe.py --wait 0 --out local/experiments/E051/donor-wait0-001
python3 experiments/E051-castle-star-slot-overwrite/donor-wait-pilot/observe.py --wait 384 --out local/experiments/E051/donor-wait384-001
python3 experiments/E051-castle-star-slot-overwrite/donor-wait-pilot/observe.py --wait 512 --out local/experiments/E051/donor-wait512-001
python3 experiments/E051-castle-star-slot-overwrite/donor-wait-pilot/observe.py --wait 640 --out local/experiments/E051/donor-wait640-001
```

Each directory retains `movie.fm2`, immutable `start.json` with source commit,
clean-launch status, toolchain/input/config hashes and command; `trace.csv`;
callback/yield `sequence.csv`; worker `complete.json` or `failure.txt`;
`run.log`; and `run.json` with final status, verified counts/comparisons and all
top-level output hashes. The driver detects Lua errors, enforces180 seconds per
run, and terminates/kills its own child process group on failure or timeout.
Partial evidence is retained. Runtime errors do not justify automatic reruns.

`definition.json` pins the immutable plan, four runtime files, source movie and
attribution, archived donor evidence and runtime/toolchain sources. This README
and parent catalog documents are mutable and deliberately excluded from runtime
pins. No ROM, emulator binary, full RAM dump or generated diagnostic movie is
added to tracked experiment files.
