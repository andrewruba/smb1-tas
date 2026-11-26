# E019 pause and random-number clock

**Existing FCEUX evidence confirms RNG phase control while gameplay is paused,
including a 32,767-frame return to the original seven RNG bytes.** This write-up
audits artifacts produced in the previous session; it adds no emulator runs or
input trials. The extreme case changes the RNG through a full cycle while the
observed gameplay state remains frozen. It does not save elapsed time.

The three native families contain **263 explicit entries: 260 modified inputs
and three explicit no-ops, with 262 distinct movie hashes**. The pilot has four
entries, the grid 257, and the full-cycle family two. This uses 263 of the arm's
512-entry bound. Automatic direct/restored baselines, diagnostic replays and
FCEUX verification are counted separately below.

## What FCEUX actually recorded

The selected 52-frame pause uses Start on row 12190 and unpauses on row 12242.
Its original-start FCEUX trace records every frame from 12185 through 12300.
Across **all 52 paused frames, 12190–12241**, each of 105 logged fields remains
equal to its value after 12189. These include Mario's position/fractions/speed,
camera, engine state, game timer/divider, interval phase, frame counter, all six
logged enemy slots and cannon timers. All seven RNG bytes continue changing.
Raw saved input, pause status and the pause debounce timer also change; the
claim is not that all NES RAM freezes.

The long movie pauses on row 12190, stays paused through 44956, and unpauses
on 44957. Its FCEUX trace records only **44950–44960**. At 44956 it matches the
12189 reference from the short run in **every logged field except the external
frame number and pause status**. In particular, the seven RNG bytes equal
`4f 65 fb 30 c6 a7 2a`. The reference is valid across these two original-start
movies because both preserve the same R000 prefix through row 12189.

| After-frame | Event | World X | Y | Game frame counter | Interval | Timer divider | RNG bytes, hexadecimal |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 12189 | Before either pause | 3013.9375 | 80 | 94 | 9 | 14 | `4f 65 fb 30 c6 a7 2a` |
| 12190 | First paused frame, short trace | 3013.9375 | 80 | 94 | 9 | 14 | `a7 b2 fd 98 63 53 95` |
| 12241 | Last paused frame, short trace | 3013.9375 | 80 | 94 | 9 | 14 | `f9 d6 25 89 c2 d1 54` |
| 44955 | Long pause, one frame before return | 3013.9375 | 80 | 94 | 9 | 14 | `9e cb f6 61 8d 4e 54` |
| 44956 | Full-cycle endpoint | 3013.9375 | 80 | 94 | 9 | 14 | `4f 65 fb 30 c6 a7 2a` |
| 44957 | Long movie unpaused | 3016.4375 | 84 | 95 | 8 | 13 | `a7 b2 fd 98 63 53 95` |

The seven recorded paused tail frames 44950–44956 keep the same 105 fields
fixed while RNG changes each frame. Unpausing resumes player motion and timer
decrements. The intervening long-pause frames were not logged: continuity over
the entire 32,767-frame interval is supported by the source path and matching
endpoints, rather than a saved after-frame trace of every intervening frame.
Neither trace is a complete RAM-equality assertion.

## Source recurrence versus observed cycle

The verified disassembly's NMI reads input and handles pause first. Pause skips
game timers and `FrameCounter`, but execution still reaches the RNG update;
it later skips the main game engine (`external/smb1-disassembly/src/prg.asm`,
lines 115–158 and 186–189). `PauseRoutine` loads a 43-frame debounce timer and
updates it independently (lines 199–235), so Start cannot provide costless
repeated phase changes.

The RNG update rotates seven bytes right, feeding bit 7 of the first byte with
the XOR of bit 1 in the first two bytes. The compact evidence checker recomputes
this finite recurrence from the observed 12189 state. Its first full seven-byte
return is 32,767 steps, with 32,767 distinct states. That is a **source-model
result for this observed state**. The independent FCEUX evidence establishes
the predicted actual-input endpoint and verifies the recorded intermediate
transitions. The checker also verifies all **889 per-byte ROR instruction-hook
snapshots** in the two existing FCEUX windows against the recurrence.

No game-memory writes, arbitrary RNG seed assignment, modified emulator or
altered ROM are involved. Pause chooses a later point on the game's natural
RNG sequence, at the cost of the corresponding real frames.

## Cannon effects and timing cost

The 256 modified grid entries pause at row 12080 or 12190 for each duration
45–172, then resume the original input suffix shifted by that duration. There
are 138 observed accepted rightward lower-cannon shots through frame 12600.
The earliest game-relative shot is 12223, two active-gameplay frames before
R000's 12225; 13 entries attain it. No modified pilot entry produces an accepted
rightward lower shot within that horizon.

The retained 52-frame candidate fires at real frame **12275**, or game-relative
12223. FCEUX confirms slot 2 allocation at 12274 and accepted rightward flight
at 12275, Y184, state1, direction1. It is **50 real frames later than R000**.
Across the entire grid, the earliest real accepted shot is 12271, still 46
frames later. The pause-excluded coordinate is a diagnostic, not a speedrun
score. No next-level improvement or complete-run saving is established.

Selected movie: [52-frame pause](../candidates/pause-52-earlier-game-shot.fm2),
SHA-256 `7de07683b9dd0f7c7c8cebf2b4ec528fce9ed155ca4f196eb79f2e9ed8cff980`.
The full-cycle movie remains local-only at
`local/experiments/E019/pause-cycle/candidates/p12190-d32767.fm2`, SHA-256
`39d2c4ff9219ab01a0f85081086543c99a57f2bd191f7a41e084a825b5ddec15`.
The existing `generate.py cycle` family reconstructs its four edit segments;
its parent is R000 padded with neutral rows to 44960, SHA-256
`085407bccfd611e4a105d1fb5ceac9d753f7900c442c4dc79f703b95eb22cd25`.

## Counts, controls and retained evidence

| Existing work | Explicit entries | Additional controls or observations |
| --- | ---: | --- |
| Pilot: 12210, durations 45/46/64 | 4 | One direct and one restored baseline |
| Grid: 12080/12190, durations 45–172 | 257 | One direct and one restored baseline |
| Cycle: 12190, duration 32767 | 2 | One direct and one restored baseline |
| Native effect observers | 0 new | Replayed the pilot/grid's 261 entries; two direct and two restored baselines |
| Original-start FCEUX | 0 new | Two selected movies; 52-frame and full-cycle windows |
| Current evidence audit | 0 | Read existing files, check hashes and recompute source recurrence |

All three harness runner logs report restored-baseline checks passed. This
audit independently compares each saved no-op's complete terminal RAM with
its saved direct baseline and verifies all 263 exported candidate hashes.
Both native observer logs report restoration passed; their saved no-op effects
also equal the direct baseline. The repeat checks themselves are recorded
original-run assertions, not newly executed emulator checks.

[Summary and provenance](evidence/summary.json) preserve run dates, original
source commits and dirty flags, tool/movie/ROM/config hashes, native controls,
FCEUX manifests/settings, exact compared fields and source-artifact checksums.
The original-start FCEUX setup is pinned 2.8.0, NTSC, original PPU. Pilot and
cycle native runs recorded dirty working trees; the grid recorded a clean tree.
Hash provenance is preserved rather than inferred from the current checkout.

[Screening](evidence/screening.csv) retains all explicit and direct-baseline
terminal results; [effects](evidence/effects.csv) retains the pilot/grid cannon
observations; [candidate hashes](evidence/candidate-hashes.csv) retain the full
small input catalog. Selected [native](evidence/native-checkpoints.csv) and
[FCEUX checkpoints](evidence/fceux-checkpoints.csv) contain the decisive states.
Full traces, instruction logs, movies other than the selected 52-frame movie,
and screenshots remain under ignored `local/experiments/E019/`.

Recheck the compact artifacts without launching an emulator:

```sh
python3 experiments/E019-code-inconsistencies/pause/evidence/summarize.py
```

The original full-cycle plan predicted frozen gameplay and RNG equality after
44956, followed by resumption on 44957. The existing observations support that
endpoint prediction with the recording limits stated above. There is no record
promotion or alteration of R000.
