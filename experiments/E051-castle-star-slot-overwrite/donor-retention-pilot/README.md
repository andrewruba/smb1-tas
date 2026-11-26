# E051 — two fixed donor retention jumps

Both fixed replays completed from clean commit `1a82b10`. This is a reachability
follow-up to the canonical waits, not a timing candidate or an adaptive search.
The original walkathon movie is by [Mars608 and HappyLee](https://tasvideos.org/10180S),
published as [6972M](https://tasvideos.org/6972M). Original headers and attribution
remain intact in both diagnostic derivatives.

The completed wait512 and wait640 runs have all five ordinary enemy slots
occupied from7624 through7696, then enter engine11 at7697 following the staircase
Spiny contact. The exact new hypothesis is that a single earlier jump can avoid
that contact. The two fixed release times are intended to allow different slot
turnover and occupant ages; the old waits died before that proposed turnover.
Neither survival nor useful castle allocation is assumed.

## Exactly two whole movies

Preserve all original donor bytes through frame7469. Insert a neutral wait of
either512 or768 rows. Within that insertion, make **only frames7688–7711 inclusive
A-only**, exactly24 rows `|0|.......A|||`; all other inserted rows are neutral
`|0|........|||`. There are no added Right/B inputs or repeated automatic jumps.
Resume every remaining original donor row unchanged: original row7470 moves to
7982 or8238 respectively. Preserve all original headers, commands, disconnected
P2 and the complete suffix. `plan.json` pins both generated whole-movie hashes.

The completed wait512 movie is the pre-jump reference for new wait512. Completed
wait640 is the reference for new wait768 because their bytes are identical
through7687. Both reference runs completed from clean commit
`bd110e953efbad8ec7c659601f9e8266d068e5c1`. The checker verifies their complete
manifests, start hashes, every recorded output hash and the shared input prefix.
These existing controls allocate no extra emulator replay.

## Fixed observation and failure policy

Replay each complete movie from its original start in pinned FCEUX2.8.0,
NTSC/original PPU, to actual frame9800: two runs,19,600 completed frames total.
The Lua worker is byte-identical to the calibrated first pilot except its9800
horizon and2533 snapshot count. It uses paired before/after ownership, actual
`emu.framecount`, and separately bounded coroutine-yield diagnostics. It installs
no execution hooks and writes neither controller input nor emulator state.

Save all2048 RAM bytes at frames1–32 and7300–9800 inclusive:2533 snapshots per
run,5066 total. Each run must match its completed reference on every sampled
frame through7687:420 full-RAM pairs per run,840 total (1,720,320 byte comparisons).
The first changed A input is7688, after the final reference checkpoint.

Continue the predetermined history through9800 if Mario is hit, dies or the
unchanged suffix fails. Gameplay failure is evidence, not a reason to modify
inputs. Runtime/alignment/reference/hash failure aborts and preserves output;
there is no automatic retry, repair or wider sweep. The driver retains the
first pilot's clean-launch check, start manifest, child-process cleanup and
180-second timeout. A real promising state would need a separately defined
continuation and full scoring, not an inferred gain from this delayed donor.

## Offline checks and root execution

These commands launch no emulator and write no generated movie files:

```sh
python3 experiments/E051-castle-star-slot-overwrite/donor-retention-pilot/generate.py
python3 experiments/E051-castle-star-slot-overwrite/donor-retention-pilot/check_definition.py
python3 experiments/E051-castle-star-slot-overwrite/donor-retention-pilot/observe.py --check
```

After root review and definition commit, run exactly these two histories
serially from a clean tree into fresh local directories:

```sh
python3 experiments/E051-castle-star-slot-overwrite/donor-retention-pilot/observe.py --wait 512 --out local/experiments/E051/donor-retention512-001
python3 experiments/E051-castle-star-slot-overwrite/donor-retention-pilot/observe.py --wait 768 --out local/experiments/E051/donor-retention768-001
```

Each local run retains its complete generated `movie.fm2`, immutable `start.json`,
full-RAM `trace.csv`, callback `sequence.csv`, `complete.json` or `failure.txt`,
`run.log`, config directories, and final `run.json` with status/counts/control
comparison and output hashes. Reference trace/run/start hashes are recorded in
the new start manifest. Death or a failed setup is not a validation error.

`definition.json` pins the new immutable runtime/plan, the unchanged first-pilot
runtime, source/toolchain and completed reference manifests/traces. This README
and parent catalog documents remain mutable and are excluded from runtime pins.
No files in the pinned first pilot, shared tools or global catalogs are changed.

## Completed result

Both runs pass: 19,600 completed frames, 5,066 full-RAM snapshots and 840 exact
historical prefix pairs. The added jump produces death engine 11 on **7689**,
eight frames earlier than the neutral waits. Mario's Y changes from 64 to 60
to 56 over 7687–7689; the stair Spiny remains at Y56. At the death sample,
Mario's box `[241,76,251,88]` touches the Spiny's `[246,70,255,76]`.
This is retained RAM evidence consistent with the contact, not an execution-hook
trace of the collision instruction.

Neither original attempt reaches EndFrenzy, pole loading, castle-star allocation
or the missing-flag transition. The intended later slot turnover was not tested
successfully. Different release times occur after the shared death and do not
repair it. Post-death histories remain separate from the original attempt.

The bounded result is no gain. A different avoidance/retention route and an
affordable setup would be needed to reopen this mechanism; these two failures
do not establish global impossibility. The first pilot's five-slot state and
the conditional source payoff are retained without claiming a faster ending.
