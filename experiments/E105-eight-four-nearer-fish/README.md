# E105 — Change the first flying fish's spawn phase in 8-4

R000 reaches playable fish-room control on 16354, latches the water
pipe on 16549, reaches playable water on 16719, and finishes at
17,868 displayed frames. The ordinary underwater exit already uses
the first reachable side-pipe pixel at the swimming cap
([E032](../E032-water-prefix-bound/exit-timer-audit.md)). This
experiment is in the dry fish room before that transition.

[E073](../E073-fish-bounce-turn/README.md) moved the first fish from
a 160-pixel lead to a 112-pixel lead, then verified a ceiling-height
bounce on 16504. The selected return still misses the water pipe.
A somewhat later fish can be closer and lower when Mario reaches
the outgoing jump and turn. The aim is to change where the first
bounce takes place, with time left to select water and enter at the
usual mouth on or before 16548.

In the verified `InitFlyingCheepCheep`, moving Mario's raw speed
class sets the table base, and the low two bits of the slot's
random byte select a speed and an X offset. Under moving
rightward raw speed 1–24, the selected slot-0 byte ends in 2 on
frame 16442. It predicts a fish 80 pixels ahead at raw speed 16.
At fast speed the same random byte instead predicts 128 pixels
and raw speed 24. The old E073 trace shows one actual 16442
birth with those latter values. A separate late pulse on the
spawn update may reach the lower speed while the earlier braking
schedule preserves the later camera step. The old raw
`fish-spawn-001/trace.csv` has SHA-256
`d8764d82ac6f6079ce55e2f23c6ae31d6cb2efad78593c1c72d43776960fe81b`.
The hazard position and usable contact require actual NES playback.

## Fixed birth screen

Start after 16420 of exact original-start R000 in the unmodified
NTSC PRG0 game. Mario is X3250.75/Y91, moving at raw 40.
Fill the editable window with Right+B. Use Left+B or Left+Right+B
from any update 16421–16428 for 4–11 updates. Add a separate
Left+Right+B pulse on 16441, 16442, 16443, 16441–16442, or omit
that pulse. Preserve the original movie commands and controller 2.
Run 640 changed histories through 16475 and the direct/restored
R000 control, at most 51,730 native advances.

Observe the actual first slot-0 birth, later slot-3 births, and
the exact player/camera/X speed at the birth. Favor the predicted
closer fish with a full-speed recovery. A live useful birth earns
a separately defined jump and contact family. A timing gain must
actually reach playable water before 16719 in the correct area,
then replay from power-on in pinned FCEUX through the earlier
displayed axe and the ending before record promotion.

```sh
python3 experiments/E105-eight-four-nearer-fish/fish.py --check
python3 experiments/E105-eight-four-nearer-fish/fish.py
```
