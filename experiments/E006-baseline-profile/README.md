# E006 — Baseline movement profile and setup hypotheses

**Completed analysis; no input trials and no claimed time saving.** R000 remains
17,868 frames. The shared harness, emulator, game code, and movie are unchanged.

We profiled the existing calibrated FCEUX baseline and read the byte-identical
ROM disassembly to identify setup states that earlier timing grids did not test.
The result is a [ranked hypothesis reference](HYPOTHESES.md), with measured windows,
code conditions, downstream objectives, and falsification criteria.

## What the profile actually measures

The horizon is trace frames 1–17,868, ending at the calibrated displayed axe
endpoint. Of these, 11,740 are after-frame samples in normal engine mode across
15 contiguous segments. The other 6,128 cover title/startup, area setup, scripted
engine states, and the victory transition. They are not all avoidable waits.

`profile.py` groups mode 1 / task 3 / engine 8 samples by contiguous time, world,
level, and area type. Destination-pointer writes do not split a segment. This is
an **after-frame control-state proxy**, not proof that each row executed player
control; an entry row can still represent the preceding entry routine.

For each segment we count samples per integer world-X pixel, separate visits,
longest consecutive occupancy, zero stored speed, exact position stalls,
backward steps, and sustained movement below a reference speed. X uses page,
pixel, and 1/256-pixel fraction. Camera and Y help interpret the hotspots.

- The full local `pixels.csv` has **11,411 occupied segment/pixel bins**, including
  revisits. It counts sampled positions, not time interpolated across every pixel
  Mario passes. At full speed, some pixels are skipped between samples.
- `hotspots.csv` preserves the top 100 bins. Its `samples` can combine separate
  visits; `longest_consecutive_samples` distinguishes staying from returning.
  A whole pixel of dwell can still contain subpixel motion or vertical travel.
  Y minima/maxima are raw low bytes, not physical altitude bounds across wraps.
- `submax_position_step` means absolute movement below 2.5 px/frame on land or
  1.5 underwater. These are ranking references, not state-specific lower bounds
  on completion time. Necessary acceleration, turns, swimming and setup appear.
- Movement steps exclude segment boundaries and jumps larger than 8 pixels.
  The one such discontinuity, at 15,741, is the 8-4 maze's four-page loopback;
  it preserves ordinary 2.5 px/frame motion and is not a giant backward loss.
- In `windows.csv`, position-step windows include the step **ending** on the
  start frame; their starting X comes from the previous row. Zero-speed windows
  describe stored-speed samples instead. All other frame numbers are after-frame
  FCEUX trace counters; translate carefully before choosing FM2 input indices.

This is a position/state profile, **not a CPU cycle or emulator lag profile**.
No new run was performed. The trace omits grounded/facing state, vertical velocity,
collision scratch data, parser progress, enemy slots, cannon timers and RNG.
Those omissions limit causal claims; the hypotheses name the missing checks.

## Findings worth following

| Baseline observation | Interpretation / next direction |
| --- | --- |
| 4-2 speed is zero at 6785–6803, while X still moves, consistent with collision ejection | Acquire the required camera offset with a different route/contact state; do not simply remove the stall. |
| 8-4 raised-pipe section advances 18.4375 px over 22 frames (16162→16184) | Change the earlier approach hop and collision geometry, which E003 held fixed. |
| 8-4 destination loads exactly when camera reaches 3345 at 16515 | No observed parser delay to remove; try a different grounded reversal state or camera setup. |
| 8-2 pixel 3282 is visited on 11 samples across four visits | Investigate Bullet Bill preparation, including inherited cannon cooldowns and enemy-slot occupancy. |
| 1-2 has 15 zero-speed samples at 3571–3585, followed later by 45 return steps | Couple the exit clip to warp activation and the return, rather than score the wall exit alone. |

The single highest pixel occupancy is 1-1's underground X=23: 12 samples while Y
changes. High occupancy alone does not make it the best optimization target.
Likewise, most 8-3 travel is already at the reference speed after startup; it
has no comparable internal stall in this trace.

## Evidence and reproduction

Committed [evidence](evidence/) includes segment summaries, sustained windows,
top pixel hotspots, phase boundaries, the relocation, and hashes/provenance.
The full per-pixel table is local-only at
`local/experiments/E006/profile-001/pixels.csv`; its hash is in
[evidence/profile.json](evidence/profile.json).

```sh
python3 experiments/E006-baseline-profile/profile.py \
  --out local/experiments/E006/profile-002
```

Use a fresh output directory. Defaults read E001's existing local baseline-a
trace and measurement. If absent, regenerate them with the pinned
[timing tool](../../docs/TIMING.md), and pass `--trace` and `--measurement`
together. The script verifies the trace hash, baseline movie hash, completion,
calibrated endpoint and complete frame coverage. It asserts conservation of
phase samples, pixel samples and movement steps. It does not rerun the emulator.

Source: disassembly commit `1cc3c92cbbe8cda44903657f3da332688e806a89`, verified
against the supplied ROM; [source provenance](../../docs/GAME_CODE.md).
Profile source commit: `e6e0695a60d8fe7a1328265079a993bdcbe2a2e9` (clean).
Independent reaggregation matched all segment boundaries, pixel counts, movement
statistics and CSV hashes; the loopback has no overlapping pixel bins across its
reset in this baseline. `git diff` confirms the shared harness is unchanged.
This experiment's `results.csv` leaves all savings columns empty because there
are no candidate runs. The record graph consequently does not gain a point.
