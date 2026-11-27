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
