# E048 — a tied arrival can retain a different collision phase

The three unchanged original-start FCEUX observations confirm the proposed
mechanism. Entering the final warp pipe nine frames earlier also clears the
internal frame counter nine frames earlier. Although 8-1 becomes controllable
at the same frame, the first Buzzy Beetle collision is checked on the opposite
parity and its stomp happens one frame earlier. This produces no horizontal lead in
the observed window and is not a new run-time saving.

| Observation | R000 | Failed splice | Verified suffix |
| --- | ---: | ---: | ---: |
| Before initialization clear | 7772 | 7763 | 7772 |
| After initialization clear; counter zero | 7773 | 7764 | 7773 |
| Correct 8-1 control | 7933 | 7933 | 7933 |
| Internal counter at control | 160 | 169 | 160 |
| Internal counter at 8000 | 227 | 236 | 227 |
| First Buzzy Beetle stomp | 8027 | 8026 | 8027 |
| Mario Y at stomp | 173 | 169 | 173 |

All complete input rows from 7933 onward are identical. All seven RNG bytes and
the interval timer agree throughout the retained 7932–8050 window. The failed
splice's internal counter instead stays nine ahead modulo 256. Equal arrival,
RNG and interval therefore do not establish equal enemy-collision timing.

## The executed branch explains the bounce

On 8026, R000's slot-0 `PlayerEnemyCollision` hook reads counter 253 and does not
reach the hook after the parity branch. The failed splice reads 6, passes that
branch and reaches the stomp handler. Its bounce hooks show Y169 and a vertical
speed change from +4 to -4. On 8027, R000 reads 254 and performs its stomp at Y173;
the failed splice reads 7 and skips the parity branch. The verified suffix
matches R000's collision timing. This is direct executed-branch evidence for
the source's `LDA FrameCounter / LSR / BCS` test at `prg.asm:10472–10475`.

Vertical speed first differs after 8026; visible Y first differs after 8027
(165 versus 173). All 22 specifically compared player/camera fields reconverge
at 8043 and remain equal through 8050. Horizontal position, fraction, speed,
force, cached speed and camera agree on every retained frame. The early stomp
has not bought an earlier horizontal position or landing in this comparison.
Enemy/object and counter differences remain; player-field agreement is not
full-machine equivalence or permission to merge these histories.

At 7933, the failed splice differs from R000 in 20 RAM bytes; at 8000 it differs
in 24. The verified suffix differs in five bytes at both frames: `$01eb`, coin
tally `$075e`, and three score-display bytes. Every differing byte at 7933,
8000, 8026, 8027 and 8050 is retained in
[ram-differences.csv](evidence/ram-differences.csv), without classifying the
other bytes as irrelevant. Full snapshots and execution order remain in the
hashed local evidence.

## Observer calibration and validation

The first observer failed before collecting its planned window; its unchanged
definition and [failure evidence](evidence/failed-observer-v1.json) remain
preserved. The separately pinned observer v2 passed a 32-frame startup replay,
then the three 8050-frame observations. All four runs came from clean commit
`06cdee50f9ed37fe9fe2f278336a3f7eaf834cbb`, using pinned FCEUX 2.8.0, NTSC and the
original PPU. No controller movie, ROM byte or game state was edited.

The actual first Lua yield returns at counter zero. Thereafter each game frame
has one matched before/after callback pair; the before and instruction-hook
counters match the after counter. The initialization clear spans two frames
(including 7–8 during startup), so hooks must retain their own callback owner
rather than inheriting a routine-wide frame label.

Successful totals: **24182 completed frames, 485 full RAM snapshots and 9215
matching archived field values**. Each longer observation also matches all
2048 bytes of the calibration on frames 1–32: 96 full-RAM pairs. Lua yields are
counted separately. Failure detection now requests prompt emulator termination
and retains diagnostics. No new input history or full-finish replay was added.

```sh
python3 experiments/E048-tied-entry-phase/catalog.py --check
```

This validates existing hashes, callback ordering, observations and compact
results without emulating. [results.json](evidence/results.json) records source,
movie/runtime/output hashes, counts, comparisons and decisive hooks. Ignored
run directories are `local/experiments/E048/calibration-v2-001/` and the
`r000-v2-001/`, `failed-splice-v2-001/`, `verified-suffix-v2-001/` siblings.

## Research consequence

Retain the internal counter separately from movie time, interval and RNG when
comparing tied continuations. The offline contact index now exposes these
bytes directly. A useful next input family needs a specific contact where the
alternate parity improves a scored continuation; this observed early stomp
alone supplies no measured time gain. R000 remains the 17868-frame benchmark.
