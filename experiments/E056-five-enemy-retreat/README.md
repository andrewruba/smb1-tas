# E056 — Retreat from the five-enemy staircase setup

Completed diagnostic: [RESULTS.md](RESULTS.md) combines the original retreat,
[active braking](active-brake/README.md) and [early jump](stair-pass/README.md).
The final history is alive with five slots through7900, but its oldest Spiny is
already16pixels behind the earliest castle-retention gate. No ending or runtime
improvement is verified. The sections below preserve the original experiment
definition; follow-ups each have separately committed definitions and evidence.

## Hypothesis and objective

Parent: R000 and E051's canonical donor wait512. This is a reachability fixture,
not an R000 timing candidate. The slower source movie is the Mars608/HappyLee
walkathon donor10180S, whose attribution and immutable bytes remain in E043.

E051 reached five occupied ordinary slots at7624, but the stair Spiny killed
Mario7697. Its in-place jump died7689. A48-frame Left-only retreat starting7670
may avoid that known collision by moving down the stairs. Holding camera3188
can then expose actual enemy retirement/replacement while Lakitu remains active.

The primary gates are original-life survival with five slots at7697, and living
slot turnover through7770. Observe to7900 for later survival or failure. These
are diagnostics. Actual five-slot occupancy **at castle star creation**, missing
pole-flag behavior, contact height, next-section time and full-run saving remain
unmeasured prerequisites. No frame-rule saving is asserted for this delayed donor.

## Code facts and untested projections

Verified source: `external/smb1-disassembly/src/prg.asm`.

- Player ground/air movement and friction:4729–4795,4999–5138. A left retreat
  changes the incoming speed assumed by the donor's later jump. Its old suffix
  cannot be treated as a validated departure.
- Spiny landing/direction:11786–11824. Moving Mario does not turn an already
  grounded Spiny toward him. Offscreen erasure:10168–10217.
- E051 measured camera3188, MarioX3426.4375/Y64 before the new input. Slot4 lands
  at7682, X3434.5/Y56, then moves left. The staircase descends to the left.
- The old slot3 is already too far left for direct castle retention. Under
  unchanged motion, slot2's right erasure is projected7741, the next eligible
  egg7752, slot3's left erasure7870 and a later eligible egg7880. These are
  conditional arithmetic, **not new emulator observations**; contacts can change
  them. Restoring a count of five alone would still not prove a usable pack.

## Frozen reproduction and bounds

`plan.json` defines one movie: preserve the donor through7469, insert512 rows,
Left-only7670–7717 inclusive and neutral everywhere else in the insertion.
Original row7470 resumes7982, beyond this pilot's horizon. Commands, P2 and all
original bytes outside the insertion are preserved. No memory/ROM/register
modification, controller feedback or new reset is used.

One original-start replay in pinned FCEUX2.8.0, NTSC/oldPPU, to7900 completed
frames; timeout180seconds; no retry. Capture full2KiB RAM on1–32 and7300–7900:
633 snapshots. Verify402 shared-prefix snapshots through7669 against the
completed E051wait512. Callback ownership and actual emulator counters are
validated by the established E051 observer, copied here with only its output
namespace, horizon and row count changed. Pinned ROM/emulator/source/control
hashes and a clean committed definition are required before launch.

The custom FCEUX driver is justified because this canonical donor has an
original-start FCEUX control; native donor equivalence is not established.
V3's native checkpoint runner must not silently substitute a different start.
Shared-prefix release variants are deliberately deferred until a usable living
checkpoint exists. Any new continuation needs a separate frozen definition.

```sh
python3 experiments/E056-five-enemy-retreat/observe.py --check
python3 experiments/E056-five-enemy-retreat/observe.py --wait 512 --out local/experiments/E056/retreat48-001
```

Large traces, manifests and generated movies are local-only in that output
directory. Small selected evidence and a useful movie will be retained after
review. Definition commit is recorded in each immutable run's `start.json`.

## Results

The first launch failed during SDL display initialization (exit255), with no
trace/sequence/completion output. It supplies no gameplay result.
`display-retry.json` preserves that failure and defines one explicit fresh-output
retry with desktop access and byte-identical inputs/runtime. See `results.csv`;
all saving fields remain unmeasured.
The retry completed7900frames and all402 historical control pairs matched.
See [RESULTS.md](RESULTS.md) and reproducible `check_results.py`: the retreat
survives7697 and refills slot2 at7752, but dies7859 after neutral airborne
coasting carries Mario down to the floor. This is162 additional survival frames,
not a run-time gain. A living original-life checkpoint at7770 is retained in
`candidates/retreat48-diagnostic.fm2`; the same full movie later dies.

Both later continuations have now completed; see RESULTS.md and their own
checks. No record promoted. A bounded failure does not rule out other routes.
