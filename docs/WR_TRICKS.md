# Current WR tricks — SMB1 NTSC warps

Baseline: [HappyLee, TASVideos #1715M](https://tasvideos.org/1715M), **17,868 inputs / 4:57.310 TAS timing** (4:54.032 RTA), checked 2026-11-25. Route: **1-1 → 1-2 → 4-1 → 4-2 → 8-1 → 8-2 → 8-3 → 8-4**. Local movie: `movies/reference/happylee-smb-warps-1715M.fm2`.

**Search principle: evaluate the whole setup → trigger → payoff, retaining temporarily slower states that enable a better exit.**

| Trick / location | How it works and what must be set up | Payoff / useful evaluation horizon |
| --- | --- | --- |
| **Fast acceleration and Left+Right braking** — starts, pipe exits, turns | Backward-facing short hops accelerate faster; brief Left+Right input brakes sharply. Facing, speed, and subpixels matter. [Mechanics][mechanics] | Movement improves locally, but preserve the resulting state through the next obstacle. A predecessor's half-pixel acceleration gain unlocked a better 8-2 boundary. [History][acceleration] |
| **Wall / exit-pipe clipping** — 1-2; building block for 4-2 | Align speed and subpixels, partially enter a solid edge, then reverse steering so collision ejection pulls Mario through. [Mechanics][mechanics] | In 1-2, pass the exit obstruction to reach the warp zone. Evaluate through warp-pipe entry. This is collision traversal; destination manipulation is the additional step in 4-2. [Route notes][route] |
| **Ordinary flagpole glitch** — 1-1, 4-1, 8-1 | Clip into the pole's base block and touch the pole internally, bypassing flag lowering. Prepare the approach and contact height. [Original explanation][flagpole] | Short payoff after precise alignment. Compare the next level's start, including the remaining ending sequence. |
| **Camera offset → wrong warp** — 4-2 | Bumps/clipping move Mario right relative to the camera; enter the later pipe while the earlier vine destination remains loaded. The vine need not appear. [Mechanics][mechanics] | Delayed payoff: reach the warp area without climbing the vine. Score destination plus arrival time. HappyLee chose the lower/floor line; the faster top line still missed the earlier boundary by two frames. [Baseline notes][baseline] |
| **Bullet Bill flagpole glitch** — 8-2 | Arrange a usable cannon shot through earlier movement/enemy manipulation, then align the Bill bounce and pole-base contact. [Setup history][bullet] [Route notes][route] | The enemy-assisted ending also skips the castle walk. [Mechanics][mechanics] Evaluate from before shot setup through the next level; waiting for the right Bill can pay back later. |
| **Firework avoidance / ordinary ending** — 8-3 | This route deliberately skips the flagpole glitch: its earlier pole contact would leave a timer ending in 3, causing three fireworks. [Author's explanation][author] | A locally faster trigger can produce a slower transition. Include fireworks and ending time in the objective. |
| **Pipe walljump** — 8-4 raised-pipe section | Partially enter the wall with feet aligned to a block boundary; a temporary floor check permits another jump. [Mechanics][mechanics] | Reach the raised pipe. Preserve approach subpixels, height, speed, and jump timing; evaluate successful pipe entry. [Route notes][route] |
| **Scroll ahead → turn back → wrong warp** — 8-4 flying-fish section | Load the later destination by scrolling forward, then return to the earlier pipe; it now leads underwater. [Mechanics][mechanics] | Delayed payoff after intentional backward travel. Evaluate through underwater arrival. HappyLee's actual one-frame improvement came from faster turning here. [Author's account][author] |

**Timing rule:** pre-final level transitions are gated by the game's 21-frame interval; compare actual next-level start frames. A small saving matters if it crosses the boundary; a larger one can be absorbed by remaining slack. Final 8-4 can yield individual-frame gains. [Mechanics][mechanics]

See [frame rules and scoring](FRAME_RULES.md) for boundary examples and search objectives.

**Search policy (our inference):** start branches before setup; keep candidates with distinct camera offsets, destination/parser state, subpixels, facing, enemy state, and timer phase. Score the intended destination or next playable section, then replay the complete movie. Preserve full savestates. Treat the ending-screen checkpoint in our verification scripts separately from the TAS timing endpoint.

Useful [RAM watches][disassembly]: world X `$006D:$0086`; camera X `$071A:$071C`; X fraction `$0400`; speed `$0057` and fractional speed `$0705`; destination `$0750/$0751`; collision/scroll timer `$0785`; interval phase `$077F`. These watches explain setup; they are not a complete state representation.

[mechanics]: https://tasvideos.org/GameResources/NES/SuperMarioBros
[acceleration]: https://tasvideos.org/1330M
[flagpole]: https://tasvideos.org/1796S
[baseline]: https://tasvideos.org/2964S
[bullet]: https://tasvideos.org/2362S
[author]: https://tasvideos.org/HomePages/HappyLee
[route]: https://tasvideos.org/7110S "Later tied run: corroborates shared mechanics; its 4-2 top clip is not the baseline's chosen line"
[disassembly]: https://6502disassembly.com/nes-smb/SuperMarioBros.html
