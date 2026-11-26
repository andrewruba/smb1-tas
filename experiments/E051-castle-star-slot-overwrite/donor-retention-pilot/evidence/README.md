# Independent retention-pilot review

Both fixed retention histories fail at **frame 7689**, eight frames before the original stationary-wait death at 7697. The A pulse is accepted at 7688, but the rising player collision box touches the nearby stair Spiny on the following frame. Neither first attempt reaches the pole or castle, and neither produces a slot 5 flag-to-star replacement.

This is an offline review of `donor-retention512-001` and `donor-retention768-001`, both completed from clean source commit `1a82b100380a9dbb28489559e3e1ff2d294af349`. No emulator work, input edits, or additional candidate family was performed.

## Exact contact checkpoints

The complete 2,048-byte RAM snapshots agree between the two runs at all 422 sampled frames through death: frames 1–32 and 7300–7689. The table applies to both runs. Mario remains X3426.4375 and the camera remains 3188.

| Frame | Internal counter | Engine | Mario Y/state | Mario bbox | Spiny 4 X/Y/state | Spiny 4 bbox |
| --- | ---: | ---: | --- | --- | --- | --- |
| 7687 | 144 | 8 | 64 / ground 0 | `[241,84,251,96]` | 3431.5 / 56 / ground 0 | `[247,70,255,76]` |
| 7688 | 145 | 8 | 60 / jumping 1 | `[241,80,251,92]` | 3431 / 56 / falling 1 | `[246,70,255,76]` |
| 7689 | 146 | 11 | 56 / jumping 1 | `[241,76,251,88]` | 3431 / 56 / falling 1 | `[246,70,255,76]` |

At 7688, A is set and Mario's vertical speed is `$fc` (−4), confirming jump acceptance. At 7689, TimerControl becomes 255 and engine 11 begins. The boxes now touch at Y76 with overlapping horizontal spans. This is consistent with the source's inclusive player/enemy contact on an even internal counter. These observations contain no CPU hooks, so the contact explanation is based on saved RAM and verified source, not a recorded instruction path.

Both runs first fill all five ordinary slots at 7624. They retain that inventory while Mario remains in normal engine 8 through 7688: **65 frames**, rather than the earlier stationary wait's 73. Slot 4 had landed on the stair at 7682, Y56. Before death, slot 5 stays inactive, StarFlagTask stays zero, Lakitu remains state 0, and camera 3188 never reaches the later parser prerequisites. Later checkpoint reloads are excluded from this first-attempt conclusion.

## Verification and provenance

- Both completed runs contain 9,800 actual frames, 9,801 Lua yields and 2,533 full-RAM samples.
- Re-running the frozen offline validator confirms 420 historical prefix snapshots per run, through 7687: 840 full-RAM pairs / 1,720,320 byte comparisons total. Callback ownership and exact generated movies also pass.
- All 27 definition pins, all six listed output hashes per run, and 14 current files per run matching their launch-time hashes pass. These include each movie, donor, ROM, emulator, runtime scripts and reference evidence.
- FCEUX rewrote `config/fceux.cfg` into its expanded configuration on exit. Its launch hash is verified against the frozen driver's exact initial text; each different post-run hash is recorded separately. Post-run PAL 0, NewPPU 0 and VideoDriver 2 remain correct. The current file is not falsely claimed to match its initial hash.

`evidence.json` preserves the checked paths/hashes, runtime counts, five decoded checkpoints per run, and the six full-RAM snapshots at 7687–7689. Its SHA256 is `58f2b01a8cbcfa183a75858211da2deed02b011d082a16038fb9b91738449aeb`.

This closes these two fixed A-pulse histories. It does not establish that every avoidance or five-slot transfer policy fails, and it supplies no timing improvement.
