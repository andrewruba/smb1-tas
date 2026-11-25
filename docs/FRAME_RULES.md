# Frame rules: objectives for SMB1 searches

Scope: the original NES **NTSC warps** baseline in [WR_TRICKS.md](WR_TRICKS.md).
The measured finish convention and first underwater control-ready predicate are
in [TIMING.md](TIMING.md).

**Optimize arrival in the intended next playable section. Earlier flagpole contact is an intermediate result, not proof of saved run time.**

## What the 21-frame rule means

For ordinary pre-final level endings, transition timing groups progress into 21-frame intervals. Reaching the ending sooner can merely increase the remaining wait: the next level still begins on the same frame. Crossing an earlier boundary advances that start, typically by 21 frames. Final 8-4 can produce individual-frame improvements because the run ends without another level transition. [TASVideos mechanics](https://tasvideos.org/GameResources/NES/SuperMarioBros#The21FrameRule)

The **downstream saving** is quantized; the **local saving needed** depends on distance to the boundary. Do not require every candidate to save 21 local frames. Equally, do not count every earlier flag touch as a run improvement.

Illustration only: assume transition eligibility gates at frames 1000 and 1021, identical downstream loading cost, and a readiness event that can use a gate on that frame:

| Candidate | Ready for transition | Gate reached | Saving at the next section |
| --- | ---: | ---: | ---: |
| Baseline | 1005 | 1021 | 0 |
| Four local frames faster | 1001 | 1021 | 0 |
| Five local frames faster | 1000 | 1000 | 21 frames |

The fifth local frame is decisive; the preceding four are useful progress toward it. These numbers are **not calibrated movie frames or a formula for the ROM**. HappyLee's actual 4-2 notes describe a faster-looking line that remained two frames short of the earlier boundary, leaving room for an entertaining alternative with the same total time. [Baseline notes](https://tasvideos.org/2964S)

## What to measure

Flag contact starts a sequence that can include flag lowering, walking, timer conversion, fireworks, interval waits, and loading. A flagpole or Bullet Bill glitch changes that sequence. Determine when the transition becomes eligible and when the intended next section becomes playable. The code uses interval timers and other conditions, including music completion; it is more complex than a single flagpole-completion check every 21 frames. [Disassembly](https://6502disassembly.com/nes-smb/SuperMarioBros.html)

For a controlled comparison from the **same full starting savestate**, record:

- **Primary score:** `baseline_next_playable_frame - candidate_next_playable_frame`, measured on the same frame counter and equivalent control-state event in the intended area.
- **Diagnostics:** flag/pipe contact, relevant ending-state transitions, destination, interval phase, and measured distance to the previous achievable boundary. Mark that distance unknown until the relevant gate is understood.
- **Continuation state:** position/subpixels, velocity, camera, destination/parser state, enemies, and timers. Equal arrival times can leave different opportunities later.
- **Final verification:** replay from the original start in the pinned FCEUX setup, using the same run-completion timing convention as the baseline.

Classify results explicitly: **local improvement only** (same next-section start), **boundary crossed** (earlier start), or **state/setup improvement** (potential later benefit). Preserve promising partial gains and combine them; compare downstream state before pruning on local time alone. These are our search-policy recommendations.

## Constraints for the searching agent

1. Continue past the flagpole and all ending costs before claiming a level gain. Include fireworks; a faster contact can make the outcome worse.
2. For wrong warps, start before the camera/position setup and evaluate the correct pipe destination and arrival. Measure individual pipe/room transitions; do not assume every one has the same 21-frame gate.
3. Preserve timer phase in savestates. Do not substitute `emulator_frame % 21` or `ceil(frame / 21)` for observed game behavior.
4. For final 8-4, optimize the agreed finish event at single-frame resolution. Our verification scripts' later ending-screen checkpoint proves completion; it is not the TAS timing endpoint. Shortening an input file alone does not prove earlier completion.

Useful timer watches: `$077F` (`IntervalTimerControl`, reload value 20), `$0747` (`TimerControl`), `$07A0` (`ScreenTimer`), and `$07A1` (`WorldEndTimer`). Pause/master timer control can suspend updates, so log actual phase and state transitions. These addresses are diagnostics, not a standalone scoring oracle. [Disassembly](https://6502disassembly.com/nes-smb/SuperMarioBros.html)
