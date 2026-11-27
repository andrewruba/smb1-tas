# E095 — Enter the 8-2 flagpole base from the direct staircase route

R000 uses a Bullet Bill to grab the pole at Y165 on 12475 and
starts ending conversion on 12476, skipping the castle walk.
Playable 8-3 starts on 13122. The ordinary no-fireworks timing
path needs the six-interval timer by 12828 to start on 13101.
E016's fast staircase route reaches the pole on 12374 but pays
for the ordinary descent and castle walk, starting 8-3 on 13185.
This test looks for a different contact at the base. Its timer
digit, fireworks and conversion still have to be measured.

E016's fast-prefix `phase-p1-j12308-h4-straight` is at
X3445.4375/Y166 and raw speed zero after the first base contact on
12362. The stock-prefix version is 0.75 pixel farther left at the
same contact. With continued Right+B both are ejected away from
the base. This fast-prefix pose is close to the translated E028
8-3 contact. E028 uses Left+Right on the next update with Right
masked by collision, then coasts and grounds inside the base.
It applies a fresh Left+Right+A with a small negative raw speed
to avoid another ejection and grabs at Y164. A Y164 grab skips
the flag descent but can still pay for the castle walk. If Mario
retains a high cached speed through a useful floor contact, the
fresh jump can take the −5 profile and visit the Y165–167 band.
The full ending sequence needs its own replay evidence.

Source anchors are `JumpSwimSub`, `X_Physics`, `ImposeFriction`,
`PlayerBGCollision`, `ImpedePlayerMove`, `HandleClimbing`,
`FlagpoleRoutine` and `PlayerEndLevel` in the verified PRG0 listing.
Airborne neutral input can leave cached speed untouched. A fresh
jump reads that cache before the horizontal update. The outcome
depends on the elapsed contact ordering and actual position.

## Fixed descent and base-contact screen

Use the original-start E016 phase export, pinned by SHA-256. Replay
through 12309 with the stock NES game. For each force schedule, omit
Right from the first 0–51 rows beginning on 12310, preserving B and
A. Do not alter 12361–12362. At the observed running cap a coast
can change the retained force without a displacement change. Check
the before-contact position and the actual first contact in replay.

On 12363 test neutral, Left or Left+Right. On 12364 use neutral.
On 12365 test neutral, Right or Left+Right. On 12366 try A alone,
Left+A, Right+A or Left+Right+A.
Coast from the fresh jump through 12378 and preserve both the
second controller and original commands. Record exact X, height,
speed and cache on each contact and ground update. Observe the
first flag grab, its engine and height, and immediate conversion.
Any promising grab earns a bounded continuation through playable
8-3 and then full original-start FCEUX if it beats R000's split.

Two force batches of 26 schedules each test 936 distinct controller
histories per batch, with a combined ceiling of 154,062 native updates
including controls and restoration checks. Keep full native
observations under `local/experiments/E095/`.

```sh
python3 experiments/E095-eight-two-direct-base/base.py low --check
python3 experiments/E095-eight-two-direct-base/base.py low
python3 experiments/E095-eight-two-direct-base/base.py high
```

## Transfer result and timed delay

The two batches record 1,104 floor poses inside the base and 472
direct Y164 grabs on 12368. Every direct grab retains leftward
movement. No sampled embedded floor retains the running-speed
cache and no sampled grab starts conversion within the initial
horizon. The E028-style contact works in 8-2. It skips the flag
descent, with the castle walk and timer still to measure.

Take four exact 12365 floor states at X3446.375 or X3446.5 with
distinct movement or force. The initial direct grab occurs with
clock 343. The ordinary gameplay clock first reaches 342 on 12371,
so a grab on 12372 or later can avoid three fireworks. Try A on
12370–12374, using Left+A or Left+Right+A. The intervening grounded
updates use neutral, Left, Right, Left+Right, or alternating
Left+Right and Right starting with Left+Right. Use neutral on the
second jump update and neutral, Right, or Right+B on the third, when
the Y164 grab may occur. Right may affect the movement direction
stored on attachment. Add the three immediate steering variants for
each seed. Inputs after 12378 are inherited.

Replay through 13280. Score the actual grab and movement direction,
conversion start, fireworks selection, six-interval timer write, and
fully playable 8-3. The four batches have 152 changed entries each
and one parent control followed by one restoration check. The combined
update ceiling is 613,100. An earlier
8-3 requires an original-start full FCEUX check through the displayed
axe and ending. If the fastest transfer remains later, independently
verify it as a section result.

```sh
for seed in near-low near-high deep-low deep-high; do
  python3 experiments/E095-eight-two-direct-base/timing.py "$seed"
done
```

## Verified 8-3 arrivals

Pinned FCEUX confirms the [direct base grab](candidates/direct.fm2)
at Y164 on 12368. Right on that update stores rightward movement.
The flag descent is skipped, and Mario still walks to the castle.
Conversion starts on 12494 with clock 343 and three fireworks. The
six-interval timer is written on 12934 and playable 8-3 starts on
13227, 105 frames after R000.

None of the delayed takeoffs preserves a direct low grab at clock
342. The [fastest delayed route](candidates/delayed.fm2) grabs at
Y154 on 12384, starts ordinary conversion on 12542 with no
fireworks, and writes the delay timer on 12917. Pinned FCEUX
confirms its playable 8-3 on 13206, 84 frames after R000. The two
observations match all 561 compared native values and stop after
the section split. The delayed replay's first offscreen Qt launch
timed out. The minimal Qt rerun completed the window.

Even granting the direct grab a free switch to clock 342 while
keeping its 12494 conversion start, the ordinary no-fireworks
conversion would write the six-interval timer on 12869. The
conditional earlier gate needs 12828. A faster full flagpole
ending would need to remove more of the castle walk.
[Timing comparison](../E050-eight-two-screen-edge/timeline-review/README.md)

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E015-bill-route-rebuild/milestones/timer_watch.py \
  --movie experiments/E095-eight-two-direct-base/candidates/direct.fm2 \
  --out local/experiments/E095/fceux-direct-001 --start 12358 --end 13280
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E015-bill-route-rebuild/milestones/timer_watch.py \
  --movie experiments/E095-eight-two-direct-base/candidates/delayed.fm2 \
  --out local/experiments/E095/fceux-delayed-002 --start 12358 --end 13280
python3 experiments/E095-eight-two-direct-base/catalog.py
```

[Compact evidence](evidence.json) records the 1,872 base trials,
608 timing trials, and both original-start observations.
