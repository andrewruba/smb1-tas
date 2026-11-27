# E103 — Land earlier on the 1-1 bonus-room coin shelf

R000 starts the bonus room after 655, lands on the bottom at 689,
jumps onto the coin shelf on 690–707, and enters the side pipe on 766.
Surface control follows on 1048. At the ending R000 sets the
six-interval timer on 1817. The conditional earlier gate is 1816 and
the actual split criterion is correct playable 1-2 by 2465
([E047](../E047-flag-moving-direction/README.md)).
An earlier pipe entry needs adapted surface inputs and measured ending
timing. Promoting a record also requires a full power-on FCEUX replay.

The earlier E028 screen varies six entrance directions and three hold
lengths, then restores the inherited inputs at 707. Its immediate-Right
history gains 8.9375 pixels before the first landing but loses speed on
the side of the coin shelf. E069 tries initial left-wall support. This
experiment combines adjustable first-floor position with one shorter A
hold, grounded facing preparation before the first jump, or a later
running launch with a different vertical profile. The continuation may
convert earlier support into running speed without the inherited
second jump.

In the verified PRG0 source, `CheckForJumping` selects the vertical
profile from cached horizontal speed. `JumpSwimSub` switches to the
falling force when A is released. `DoFootCheck` checks the updated
vertical speed and accepts a shelf landing for a descending Y sample
with its low nibble below 5. Applying that recurrence to the R000
Y176 launch predicts a nine-A jump touches Y131 at raw vertical speed
zero on 706, one frame before the ten-A baseline landing. Reaching the
shelf under those controls is an emulator question.

The shelf lasts through X175. An ordinary running arc lasts another
twelve updates from its first descending sample at Y128–131 to its
first eligible Y176 floor sample. A finish at the pipe on 765 therefore
needs to clear the last shelf column at integer X173 on 753 and reach
the side probe at integer X195 by 765. Measure the actual engine-2
entry even when those diagnostic conditions hold.

## Fixed landing screen

Use the exact original-start R000 input movie and branch after 655
on the unmodified NTSC PRG0 NES game. For each prefix, start with
Left for one to five updates, then Right. Insert one neutral at
664 or 675, or omit it. On the bottom, use Right+B up to the
selected jump. The short profiles launch on 690–692 with A held
8–11 updates. A delayed short launch uses Right+B, Left, or
Left+Right on its last grounded preparation update. The later
profiles use Right+B up to launches on 696–702 with A held 7–11.
On every launch, switch to Right+A, then Right through 723.

This gives 945 distinct fixed edits and the direct/restored R000
control, with at most 65,051 native updates. Observe the first Y128
shelf support and Mario's actual speed, facing, and position before
and after it. Keep alternatives with different collision or launch
states. Define a separate bounded continuation from selected verified
support states before testing the final shelf clearance and side pipe.

```sh
python3 experiments/E103-one-one-bonus-shelf/scout.py --check
python3 experiments/E103-one-one-bonus-shelf/scout.py
```

Keep trial dumps under ignored `local/experiments/E103/`. All input
edits are controller 1 rows. Both-port history before the branch,
controller 2, and existing reset commands are preserved.

## Continue four distinct shelf landings

The first 945 changed inputs produce 528 measured shelf landings,
11 of them on 706. The furthest early contact is X57.75 with
raw/cache 24 and force 32. This is 2.125 pixels behind R000's
still-airborne position on 706. Another contact lands on 707 at
R000's X61.375 with different force. Two other 707 contacts retain
left or simultaneous horizontal directions as facing at raw speed 24.
The stored facing can change the acceleration on the first
Right+B update. The later running launches do reach the shelf in
some histories, but the tested right steering loses speed against
its side. None holds a competitive combination of X, speed and time.

From these four defined shelf states, omit the middle jump or launch
three or four updates after the first landing, holding A for one or
two updates. For a middle jump either keep Right+B or replace the
preceding update with Left. Use Right+B on the rest of the shelf
until frame 750, with or without a fresh final jump on 732–735
held one or two updates. The option to omit that jump tests a
straight run-off. Starting on frame 751 use neutral, the original
Left brake beginning on 752, or a shorter Left brake from 756
through 763. Keep neutral from 765 through the end of these trials.

Rerun all four input prefixes from the tested initial state and
validate the exact first shelf states. The 972 fixed continuations
and separate R000 baseline share a branch after 655 and a horizon
of 780, at most 122,405 native updates. Observe the shelf clearance
state on 753, an eligible floor on 765, and any engine-2 side-pipe
entry. A pipe entry by 765 earns a separately defined surface and
flagpole continuation. Independently replay at least the best
early shelf and the best actual entrance in pinned FCEUX.

```sh
python3 experiments/E103-one-one-bonus-shelf/continue_shelf.py --check
python3 experiments/E103-one-one-bonus-shelf/continue_shelf.py
```

## Verified result

Both native batches completed and reproduced their controls. The
continuation batch confirmed all four scout support states exactly.
None of the changed histories cleared the shelf on 753 or reached the
bottom at the required height by 765. The 25 changed side-pipe entries
occur on 767–769, with six on 767. The furthest changed row at or above
the shelf lip on 753 is X170.125, 2.875 pixels left of the ordinary
clearance threshold at X173.

Pinned FCEUX 2.8.0 confirmed the early landing and replayed the
[fastest early-shelf continuation](candidates/early-shelf-side-pipe.fm2)
from power-on. It reaches X57.75/Y128 on 706, clears the lip at
X173.25/Y130 on 755, and enters the side pipe at X196.75/Y176 on 767.
It returns to the surface on 1049, one frame after R000. The inherited
inputs do not reach playable 1-2 by the observation limit of 2520. The
first Qt launch of the continuation timed out before it recorded
frames. The offscreen rerun completed and matched all 210 compared
native field values. The separate early shelf check matched 588 values.
The [compact evidence](evidence.json) pins both results.

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 experiments/E017-acceleration-physics/physics/trace.py --movie local/experiments/E103/scout-001/candidates/l4-c0-a690h9-run.fm2 --out local/experiments/E103/fceux-early-shelf-001 --start 688 --end 723
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 experiments/E017-acceleration-physics/physics/trace.py --movie experiments/E103-one-one-bonus-shelf/candidates/early-shelf-side-pipe.fm2 --out local/experiments/E103/fceux-early-exit-002 --start 688 --end 2520
python3 experiments/E103-one-one-bonus-shelf/catalog.py
```

The earlier shelf support is verified. This family yields no earlier
side-pipe entry, next-level start, or calibrated finish. No record was
promoted.
