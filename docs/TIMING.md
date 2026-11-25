# Timing conventions for SMB1 experiments

Use **the first displayed axe-completion frame** when comparing against R000's
published 17,868-frame benchmark. Keep the earlier internal collision event,
input-file length, and later ending screen as separate measurements.

This calibration applies to the pinned Japan/USA PRG0 ROM and FCEUX 2.8.0 with
NTSC timing and the original PPU. See [setup](SETUP.md),
[toolchain.json](../toolchain.json), and the
[E001 measurements](../experiments/E001-timing-calibration/README.md).
Recalibrate after changes to emulator, core, settings, ROM, or start conditions.

## Baseline observations

Frame numbers below use FCEUX's counter in `emu.registerafter`, after that
frame's input and emulation. FM2 row numbers are one-based.

| Observation | Frame / row | Interpretation |
| --- | ---: | --- |
| Last nonneutral controller input | FM2 row 17,849 | Followed by 19 neutral rows; not the benchmark endpoint. |
| Axe handler executes; final-world operation mode becomes victory | 17,867 | Internal gameplay event. |
| Playfield sprites first disappear after axe contact | 17,868 | Published reference endpoint: 4:57.310. |
| Sprites return before bridge collapse | 17,869 | Confirms the observed one-frame visual transition. |
| Final ending text complete and ending timer expired | 18,757 | Completion check only. |

The [publication](https://tasvideos.org/1715M) gives 17,868 TAS frames and a
separate RTA measurement of 17,671 frames / 4:54.032. The
[publication discussion](https://tasvideos.org/Forum/Topics/10535?CurrentPage=3&Highlight=426859)
distinguishes the earlier active-input endpoint from the axe endpoint; a
[later comparison](https://tasvideos.org/Forum/Topics/1337?CurrentPage=59&Highlight=486725)
also identifies the sprite-disappearance frame as 17,868. Do not mix RTA timing
with the project's power-on-based comparison.

General [TASVideos rules](https://tasvideos.org/MovieRules) allow input to end
before automatic completion. This project preserves the adopted run's displayed
axe endpoint for comparable gameplay improvements. Removing its neutral tail is
not a gameplay saving if axe completion remains unchanged.

## Detect the finish and count it correctly

The ROM's `HandleAxeMetatile` routine at `$DE0E` sets `$0772` (`OperMode_Task`)
to 0 and `$0770` (`OperMode`) to 2. Detect the first transition into this state
with world `$075F=7` and level `$075C=3`; continue playback to confirm completion.
[Disassembly](https://6502disassembly.com/nes-smb/SuperMarioBros.html)

For the measured pinned setup, the displayed endpoint is **internal axe frame
+ 1**. This relationship comes from the event trace and screenshots, not an
arbitrary offset chosen to match the publication. Record both values. Check that
the visual relationship still holds when validating a prospective record; do not
assume it for other emulator configurations or substantially different endings.

FCEUX loads a zero-indexed movie row and increments its movie counter before
emulating that row. During movie playback, counter N in an after-frame callback
means N rows have been consumed; the counter continues after the input file ends.
Lua code also runs once at script load: counting returns from
`emu.frameadvance()` can include an initial frame-0 sample. Use the callback
counter instead of a Lua loop index. See the pinned
[movie implementation](https://github.com/TASEmulators/fceux/blob/c40fcf6319cf5e03cf39e4295e553045e695c22c/src/movie.cpp#L1259),
[frame execution order](https://github.com/TASEmulators/fceux/blob/c40fcf6319cf5e03cf39e4295e553045e695c22c/src/fceu.cpp#L877), and
[Lua frame counter](https://github.com/TASEmulators/fceux/blob/c40fcf6319cf5e03cf39e4295e553045e695c22c/src/lua-engine.cpp#L3271).

## Score the 8-4 underwater transition

For the first wrong warp into water in 8-4, the baseline reaches the following
control-ready state after frame **16,719**. The next input frame, **16,720**, can
run the normal player-control routine:

```json
{
  "0x075f": 7,
  "0x075c": 3,
  "0x0770": 1,
  "0x0772": 3,
  "0x000e": 8,
  "0x074e": 0,
  "0x0750": 2,
  "0x0751": 0
}
```

This is a usable `target` for the [input harness](HARNESS.md) when branching
before the flying-fish turnaround. `$000E=8` selects normal player control;
`$074E=0` identifies water. `$0750` is **AreaPointer**, and `$0751` is
**EntrancePage**. These values identify this destination, not every pipe or level.

Compare first target-match frames from the same starting state. Adding one to
both gives the same saving at the next controllable input. Preserve continuation
state and replay through the finish before claiming a full-run gain. Other level
transitions need their own destination/control predicates; never replace the
actual [frame-rule behavior](FRAME_RULES.md) with `frame % 21`.

## Verified controls and candidate checks

[E001](../experiments/E001-timing-calibration/README.md) completed five controls:
two baseline replays, removal of the 19 neutral tail rows, addition of 21 neutral
rows, and truncation before the final jump. The four completing controls share
the same axe, displayed finish, underwater readiness, and ending frames. The
missing-jump control reaches neither axe nor ending by frame 19,000. Controllers
are explicitly neutral after movie input ends.

Measure a full movie from the repository root, using a new output directory:

```sh
python3 scripts/measure_timing.py --movie path/to/candidate.fm2 --out local/timing-NEW
```

A completed measurement process is not proof of successful gameplay completion:
require its `full_completion` flag, finish events, and visual evidence.

For improvements, retain the original start/reset sequence, replay the complete
candidate in pinned FCEUX, measure the same endpoint, and reach the ending.
A headless target delta is screening evidence; it does not replace this check.
