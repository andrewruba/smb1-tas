# Independent FCEUX checks for E018

Four selected movies were replayed from their original starts in pinned
FCEUX 2.8.0, NTSC/original PPU, using the unchanged E017 read-only physics
observer. These checks confirm the local mechanisms and section timing below.
**They do not measure an E018 candidate's full-run finish or certify a record.**

| Check | Independent observation | Timing conclusion |
| --- | --- | --- |
| Airborne Down+Right pipe entry | At frame 16184's physics hook, state 1 retains LR 1 and UD 4; after the frame Mario is grounded, engine 3, Y64 | Pipe entry 16184 and next room 16354 both tie R000 |
| Missing force-class pilot | Removing only Right at 7067 changes force by +28 modulo 256 through 7109; other recorded fields match the parent, except the deliberate saved-pad change 193→192 at 7067 | A reachable hidden-state change; no downstream timing measured in this section |
| Extra hop after grounded reversal | Prep 16513 preserves RunningSpeed 40; the hop uses friction 416 with cap 24 and lands at 16534 at X3436.9375/Y128 | Confirms the state mechanism, not a room gain |
| Repaired return into water | Grounded threshold followed by cap 40/friction 456; pipe-side contact 16545 clears speed; pipe 16570 and correct water 16740 | Water is 21 frames later than R000 at 16719; full finish unmeasured |

## Evidence and checks

[effects-validation.json](effects-validation.json) includes the original
validation manifests, their hashes, exact current movie/ROM/core/worker/driver
identities, raw trace and hook hashes, settings, observed metrics and limits.
[checkpoints.csv](checkpoints.csv) retains 77 selected after-frame observations.
[instruction-checkpoints.csv](instruction-checkpoints.csv) retains 23 instruction
snapshots around frames 16183–16184 for the airborne movie and R000 control.
Both compact CSVs use explicit LF line endings and are hashed in the report.

The archive checks each source run's completion marker, contiguous frame range,
17,868 movie input rows, absence of a savestate-start header, exact emulator
command, settings, and current file hashes. The observer explicitly enables
read-only movie playback; it contains no RAM writes or savestate loads. Logging
begins at the listed section frame, while movie playback begins at original start.

The four E018 raw evidence folders are ignored local artifacts:

- `local/experiments/E018/fceux-airborne-001`, frames 16160–16360.
- `local/experiments/E018/fceux-force-pilot-001`, frames 7066–7109.
- `local/experiments/E018/fceux-turn-hop-001`, frames 16512–16540.
- `local/experiments/E018/fceux-turn-water-001`, frames 16512–16745.

Two existing, independently hashed E017 control runs are reused:
`local/experiments/E017/physics-camera-nine-001` supplies the force pilot's actual
parent; `local/experiments/E017/physics-baseline-001` supplies R000 room and water
timing plus instruction snapshots. They were not rerun for this archive.

## What is asserted

The airborne input is visible inside `X_Physics`, after direction filtering but
before movement and collision: state 1, LR 1 and UD 4. The same frame's post-movement
hook remains airborne, and its after-frame observation shows state 0/engine 3/Y64.
Thus this example enters the pipe on its landing frame. R000 uses grounded
Down-only at 16184 and reaches the next room on the same frame 16354. This proves
the selected mechanism and tie; it does not prove an earlier entry is impossible.

The force pilot equals its parent in every logged field at 7066. For every frame
7067–7109, acceleration force differs by 28 modulo 256. All other logged fields
match, except SavedJoypadBits at 7067, which changes 193→192 because Right was
removed while A+B were retained. The archive also verifies that 7067 is the only
changed input row relative to that parent. Equality of the listed fields is not
full RAM, PPU, APU or complete emulator-state equality.

The turn-hop check verifies the exact zero-speed/force 208 preparation, preserved
RunningSpeed 40, facing mismatch, friction 416 throughout the airborne interval,
and the valid floor landing at 16534. The late-water check independently verifies
a running-qualified second jump and the speed-clearing collision at 16545,
followed by the complete calibrated water-ready predicate at 16740. Its 21-frame
loss is a section comparison; no full-run failure or finish is inferred.

The unchanged observer's instruction-hook windows cover the raised pipe, but
not the pilot or turn intervals. Those three runs therefore have header-only
`hooks.csv` files, whose hashes are still verified. Their mechanism assertions
use after-frame traces; this archive does not invent instruction evidence.

## Rebuild the archive

```sh
python3 experiments/E018-transition-gains/verification/archive.py
```

This command only reads completed evidence and writes these compact artifacts.
It does not start an emulator, generate new input variants, edit shared tools,
or change the raw traces. The source assertions are based on the byte-verified
SMB disassembly; its hash and the observer hashes are retained in the report.

These are four selected checks, not an exhaustive negative result over possible
inputs. None supplies a new record or an earlier room/level transition. Consult
the individual E018 arms for their explicit search bounds and trial counts.

## Additional 4-2 continuation check

[Camera return verification](camera-return-validation.json) independently confirms
the retained earlier landing at frame 7660 / X942.0625 and qualified running-cap
jump at 7663. It coasts at raw speed −39 until the later boost reaches −40 at
7687. At the target pipe frame 7710 it is X823.375/Y125 and has not entered. Even
assuming instant maximum leftward speed from that exact landing, ordinary movement
would only reach X817.0625, short of the required alignment. This is a conditional
limit on that landing state, not a proof against other setups or glitches.

[Selected frames](camera-return-checkpoints.csv) and `camera_return_archive.py`
preserve the observation. No full-run completion is claimed for this candidate.
