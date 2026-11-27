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

## Approach the new fish

All 640 scouted histories completed. Fifty produce the predicted
16442 birth at raw horizontal speed 16. Its spawn X is 3369–3372.
The four selected histories have different actual birth X values
and are the quickest observed recoveries for each birth X at 16456.
The fastest Mario pose is X3319.375/Y128 with raw speed 37. R000
is X3340.75 on that update. The new fish may still be moving under
the pipe before Mario turns. A bounce needs to change the
turnaround enough to recover that 21.375-pixel gap.

Use each selected scout prefix through 16456. Keep Right+B and
test A launches on 16458–16476, held 6, 8, 10, 12, 15 or 19
updates. Either keep the running input or use one grounded Left+B
preparation immediately before launch. Continue Right+B through
16525. This tests one continuous approach arc across the pipe
and a live fish. It also records any useful support for a separate
fresh lip jump. The first batch has 912 changed histories and
at most 112,390 native advances including its R000 and restoration
controls. Reconfirm the closer birth on every tested history.
Record pipe support, any actual fish stomp, and destination 2/0.
An early support or bounce earns a defined continuation if it
can plausibly reach the mouth by 16548.

```sh
python3 experiments/E105-eight-four-nearer-fish/approach.py --check
python3 experiments/E105-eight-four-nearer-fish/approach.py
```

## Turn back after the earlier bounce

The 912 approach histories reproduce all four selected births.
Thirty-seven stomp the fish on 16494, ten updates before E073's
ceiling-height contact, and all 37 load water on 16512 with
continuous rightward steering. Three selected support states
vary the actual contact height and whether Mario is facing left.
At the highest selected contact he is X3414.125/Y55 with
rightward raw speed 40. The old R000 water release still requires
both the correct destination and a return to X3396–3404 at Y80.

Run 900 fixed returns from these three prefixes through their
16494 contact. Start Left+B on 16501–16512, with Right+B up to
that point. Either omit another jump or use a fresh Left+B+A
on 16530–16535 for five or seven updates. In the latter case
test with and without preceding Right+B. Apply Down alone
every other update on 16548–16562, leaving Left+B on the
intervening rows. Preserve controller 2, original commands,
and all other inputs. The common harness branch is 16420 and
horizon is 16745. The two control paths bring the bound to
309,570 native advances. Observe actual water selection,
leftward floor support, first water pipe entry and playable
water. Retain the best original-start replay for independent
FCEUX validation of the bounce and return.

```sh
python3 experiments/E105-eight-four-nearer-fish/returning.py --check
python3 experiments/E105-eight-four-nearer-fish/returning.py
```

### Horizontal limit of the measured bounce

The actual return grid covers fixed launch and braking patterns.
A separate source relaxation checks whether more flexible ordinary
steering could suffice from any of the measured 16494 stomps.
Start from the furthest-right X and largest camera value in the
37 contacts, granting both to the same state and using raw speed
40. Track exact X in sixteenths of a pixel and signed raw speed.
Every update permits a raw speed change up to two in either
direction and a cap of 40. Also grant a direct reduction to raw
magnitude 24 from above that cap and a free skid that can reset
a speed of magnitude 10 or less before friction. Allow these
reductions in air as well as on ground. Grant the camera every
positive integer step of Mario, without the scroll-position
threshold, collision timer or parser delays. Cap the stored
camera at the destination threshold 3345. This allows repeated
crossings to contribute, and keeps the highest camera value for
each identical X and speed. The model ignores Y and grants a
valid Down and landing for free at the deadline.

Use exactly 54 updates through 16548. Compare the minimum loaded
X with the latest legal subpixel 3404.9375. This relaxation covers
ordinary horizontal motion from the edited bounce states. A new
ground or wall displacement, a different scroll writer or an
earlier starting state needs separate measurement. The model
never supplies a claimed controller movie, split or finish.

The first relaxation reaches the mouth only with extra liberties.
Run a second, narrower relaxation that computes each bounce's
uninterrupted fall using its measured Y fractions and force 144.
The first possible pipe-top height and lowest floor determine
when an extra grounded velocity reduction can apply. Before that
floor, compare the earliest pipe-height frames against the least
X at full two-unit braking from the slowest-positioned contact.
If every possible pose stays east of the pipe's X3420.9375
support limit, permit the cap reduction and low-speed skid only
on updates after the earliest lower floor. The camera and actual
entry still get the generous treatment above.

```sh
python3 experiments/E105-eight-four-nearer-fish/bound.py
```
