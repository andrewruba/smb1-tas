# E240 · Compare two published Fire Mario approaches in 8-4

R000 starts 8-4 on 15223, playable room two on 15917 and playable
fish room on 16354. E129's best effective Down on 16183 reaches
X2435.9375/Y64, 1/16 pixel short of the earlier latch. E155 varies the
small-Mario wall footholds and retains that miss. E228 measures the
slower walking-category Y112 rebounds. E055 verifies that large and
small Mario have the same foot reaches. An exact running route with
Fire Mario can still differ in its upper probe, enemy clearance and
the state at the walljump.

MrWint describes the same numerical miss and a test of a
damage-assisted turnaround in his [warpless author notes](https://tasvideos.org/5862S).
HappyLee and Mars608's later [publication](https://tasvideos.org/3728M)
credits a faster turnaround. E029 already uses the latter movie for
its late fireballs, so the new comparison starts before the castle.
Measure the actual room-two and fish-room contacts in both author
movies before considering any controller transfer or power-up route.

## Fixed observations

Use the original controller rows from [MrWint 3665M](https://tasvideos.org/3665M)
and [HappyLee and Mars608 3728M](https://tasvideos.org/3728M). The
verified ZIP members and input lengths are pinned in `sources.json`.
Retain original power-on/reset behavior, both input ports and all
existing directions. Store the extracted movies and large logs under
ignored `local/`; do not change their input rows.

Use the E105 original-start read-only FCEUX observer, with NTSC and
the original PPU. Keep the last 3,500 input frames and a neutral tail
of 1,100 frames per original. This is two power-on playbacks and at
most 136,475 frame advances. The bounded input harness is unnecessary
because there are no changed controller histories. Verify room entry
using world, level, task, engine, area type and world position.

Compare elapsed frames between each playable castle room, pipe latch
and the internal axe event. Record raw and cached speed, size, crouch,
active power, effective Down, and the latest Y96 wall and Y64 upper
support before the raised entry. Observe the old 266-update latch
deadline and compare the two exact pad sequences through that step.
For the fish room, note size changes, camera selection and elapsed
time to the actual correct water entrance. Describe an elapsed lead
only where the intended destination and comparable room state match.
Neither warpless movie is a full-run warps timing candidate.

An earlier relevant transition or a genuinely different faster
contact can earn a separate transfer test from a reachable stock
warps state. A local elapsed lead does not pay for acquiring the
power-up by assumption. A project record still needs a new complete
warps movie and independently calibrated displayed-axe verification.

```sh
python3 -B experiments/E240-eight-four-fire-mario-comparison/observe.py check
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 -B \
  experiments/E240-eight-four-fire-mario-comparison/observe.py play 3665M
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 -B \
  experiments/E240-eight-four-fire-mario-comparison/observe.py play 3728M
```

## Retry the 3728M observation

The 3665M observer completed. The first 3728M process reached the
E105 driver's 60-second wall-clock limit before the capture window.
Its trace is empty. Keep that failed receipt. Rerun the same original
3728M archive, ROM, settings, frame window and neutral tail with a
145-second limit. Use an experiment-local observer that records the
same full RAM after each frame without registering per-instruction
callbacks through the early levels. The standalone observer is needed
because the reused E105 driver has a fixed short wall-clock limit.

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 -B \
  experiments/E240-eight-four-fire-mario-comparison/observe_long.py
```

## Check the grounded pipe deadline

Both author replays tie all five R000 room times. The raised pipe
latches 267 updates after room-two control and starts the fish room
437 updates after it. MrWint stands at X2436.0625/Y64 on update 266
with Right+B and no effective Down. In 3728M, update 266 is airborne
at X2435.4375/Y61. It lands and accepts Down together on update 267.

MrWint's earlier upper support gives a concrete last nine-update
movement check. Use the measured 65465 at X2423.125/Y64/raw15 and
E129's grounded small-Mario reference 16178 at X2428/Y64/raw22.
Both supports have open side probes. Verify the existing E108
horizontal calculation on the next ten Fire Mario updates and six
small-Mario updates, including their actual Down entries. While both
feet or one foot remain over the pipe, compare every simultaneous
direction and B choice before the deadline. On the deadline allow
only effective Down with optional Up or B. A fresh A leaves this
grounded route and is outside the calculation. The bound is 180,000
live motion states and four million advances per case.

Keep the farthest X for each identical horizontal state. Replay the
best Fire Mario schedule in pinned FCEUX from power-on through fish
room control, retaining both ports and the original movie commands.
Replay a small-Mario change only if it projects an earlier entry.
If either probe enters a frame early, measure actual fish-room
readiness and then test how the lead can carry to the axe.

```sh
for case in fire small; do
  python3 -B experiments/E240-eight-four-fire-mario-comparison/top_floor.py check "$case"
  python3 -B experiments/E240-eight-four-fire-mario-comparison/top_floor.py model "$case"
done
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 -B \
  experiments/E240-eight-four-fire-mario-comparison/top_floor.py play fire
```

## Verified result

Both original movies preserve Fire Mario through the axe. Pinned
FCEUX verifies the five room durations as **694, 437, 365, 870 and
278** frames to the internal axe event, matching R000 at every
comparable room boundary. The 3728M retry completes the whole window.
Of 267 compared room-two inputs, the two originals differ on 214.

| Movie | Wall support | First upper support | Earlier deadline | Actual latch |
| --- | --- | --- | --- | --- |
| 3665M | +246, X2419.1875/Y96, cache 36 | +257, X2423.125/Y64, raw 15 | +266, X2436.0625/Y64 with Right+B | +267 |
| 3728M | +246, X2419.1875/Y96, cache 40, crouched | +267, X2436.9375/Y64 | +266, X2435.4375/Y61, airborne | +267 |

Elapsed frames are relative to playable room two. After 226,580
grounded Fire Mario model advances and 5,448 small-Mario advances,
the best effective Down in both cases is X2435.9375. The Fire
leader changes only update 266 from Right+B to Up+Down+B. Pinned
FCEUX confirms the **1/16-pixel miss** on that update and the
original fish-room control frame 65645. The simultaneous Up and Down
inputs were preserved in the movie and effective Down was observed.

Both original warpless routes select water at fish-room update 160,
one earlier than R000, at X3456/Y113 with raw +1 and camera X3345.
MrWint's return reaches X3406.4375/Y80 on update 194, 15/16 pixel
farther west than R000 on that deadline. The mouth still needs
X3404.9375 or farther west. All three latch on update 195.

```sh
python3 -B experiments/E240-eight-four-fire-mario-comparison/catalog.py \
  | diff -u experiments/E240-eight-four-fire-mario-comparison/evidence.json -
python3 -B experiments/E240-eight-four-fire-mario-comparison/top_floor.py report \
  | diff -u experiments/E240-eight-four-fire-mario-comparison/grounded-evidence.json -
```
