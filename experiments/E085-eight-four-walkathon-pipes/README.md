# E085 — Locate the two 8-4 frames saved in the newer walkathon

Parent R000 is 17,868 displayed frames. Mars608 and HappyLee report that their
newer NES walkathon movie saves two frames across the first two rooms of 8-4
relative to the older walkathon. They also report an 8-2 route that jumps on a
Bullet Bill to cross a gap. Test for a different route, land/pipe interaction,
or transition sequence under the same PRG0 ROM as R000. The donors themselves
use walking-category inputs. [Newer submission](https://tasvideos.org/10180S) ·
[Older publication](https://tasvideos.org/1332M)

The verified PRG0 `HandlePipeEntry` checks the foot samples and Down before
selecting engine 3 and loading ChangeAreaTimer48. In `VerticalPipeEntry` the
game moves the player down and decrements this timer. The loaded area and
entrance mode determine the later control state. The published split alone
cannot distinguish an earlier walk/jump approach, earlier Down acceptance,
or a changed entry and emergence. Record each separately. Compare the 8-2
split only as a secondary diagnostic, using X/Y and engine to locate where
the paths first diverge in the vicinity of the gap. A claimed R000 saving
requires a faster comparable section or calibrated displayed finish using
actual R000-category controller inputs.

## Fixed comparison

Use FCEUX 2.8.0 with NTSC, old PPU and the original PRG0 ROM. Replay all three
movies unchanged from power-on, retaining their original port configuration
and reset rows. The existing E017 read-only observer writes one row of
movement and destination state per logged frame. No new controller history,
game writes, or replay adapter is in scope here.

| Case | Exact movie | SHA-256 | Logged window |
| --- | --- | --- | --- |
| R000 | `movies/reference/happylee-smb-warps-1715M.fm2` | `66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b` | 10000–17868 |
| Older | `local/reference/happylee-walkathon-1332M.fm2` | `eb92b73290823315a3f36a5e1263e754016d9db2613ec8d3fcaf005f206892ce` | 13000–24472 |
| Newer | `experiments/E043-screen-edge-ending/source/mars608-happylee-10180S.fm2` | `5c0e6031e36509fc0638dfd0ff440162459a49a742441e3cdb9f02f602c3b59a` | 13000–24429 |

The older movie was extracted unchanged from the official publication's ZIP.
The archive SHA-256 is
`80212e91aa08c7da88c66a29208113a57aef499cb7c3ff31a0b6ea36a547fad2`
and its FM2 member is `happylee4-smb-sidestroller.fm2`. The newer input and its
provenance are already stored with E043. The observer accepts both two-port
and one-port movies directly. Compare playable 8-4 initial control, each actual
pipe latch, and control in each next loaded room. All exhaustive traces remain
ignored under `local/experiments/E085/`.

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 experiments/E085-eight-four-walkathon-pipes/replay.py r000
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 experiments/E085-eight-four-walkathon-pipes/replay.py older
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 experiments/E085-eight-four-walkathon-pipes/replay.py newer
```

## Results

All three original-start replays reached the internal axe. The newer
walkathon saves both frames **before the pipe latches**. The first
three vertical transitions each take 170 frames from latch to next playable
room in all three movies.

| Room | R000 control to latch | Older walkathon | Newer walkathon |
| --- | ---: | ---: | ---: |
| First | 524 | 875 | 874 |
| Second | 267 | 421 | 420 |
| Fish | 195 | 302 | 302 |
| Water | 696 | 696 | 696 |

In the first room both walkathon movies use a slower crossing and shoreline
recovery. By the same relative frame 820 the newer movie is 1.5625 pixels
ahead. Its first-room latch is on 21868, one frame earlier relative to room
entry. E076's direct shore jump already preserves R000's uninterrupted
running line to the first pipe and avoids that shoreline recovery.

In the second room both walkathon movies ground on the raised wall at Y112,
16 pixels lower on screen than R000's Y96 wall foothold. Both begin the
rebound at relative frame393. On the next two frames the newer movie holds
A+Left. It reaches X2417.5625/Y93 at relative397 and retains rightward
acceleration through Y89 at relative398. The older movie checks the wall
from farther right, moves back from X2418.875 to X2418.1875 and ends that frame
at raw speed0. The newer movie then reaches X2437.0625/Y64 on relative420
and accepts Down; the old movie's X2434.6875/Y64 needs the next frame.
This identifies a distinct wall-support height to evaluate against R000's
deadline. The unmodified donor approach itself reaches the fish room
153 elapsed frames later than R000.

In 8-2 the newer donor's published Bill-assisted crossing reaches X2500
18 frames earlier than the older walkathon at matched room time, despite
being six late at X2450. Its playable 8-3 is 21 elapsed frames earlier.
R000 is already at X2501.4375 on elapsed1005, compared with elapsed1734
for the newer walkathon. This diagnostic establishes the route difference
and its walkathon payoff.

`python3 experiments/E085-eight-four-walkathon-pipes/catalog.py` reproduces
the [compact evidence](evidence.json). The runs add zero changed-input
histories and no R000-category timing gain.
