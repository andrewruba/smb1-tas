# E106 — Re-cross two camera pixels before the 8-4 water-pipe turn

R000 loads the water destination on 16515, enters the pipe on
16549, reaches playable water on 16719, and displays the axe
finish on 17868. [E063](../E063-fish-room-camera-recross/README.md)
loaded water at X3456 after re-crossing one integer pixel.
Its fastest tested re-cross still starts water four frames late.
[E093](../E093-eight-four-earlier-pivot/README.md) records ground
at X3455 exactly, raw rightward speed 10, facing left and camera
3343 on frame 16509. The old families did not test keeping Mario
west of X3456 while collecting two extra pixels of scroll.

`MoveObjectHorizontally` reports the signed integer movement.
`ScrollHandler` uses the previous rendered relative position and
does not scroll left. A positive one-pixel step still scrolls
when Mario has retreated below relative X112 and is at or above
relative X80. `GetPlayerAnimSpeed` can reset speed and force
on the ground when the prior cached magnitude is below 11.
These branches make repeated retreats and forward crossings
possible in the source model. Test camera and actual destination
independently because scroll alone does not guarantee parser
eligibility. A useful outcome must return onto the X3396–3404
pipe at Y80 by 16548, actually start playable water by 16718,
then replay from power-on in pinned FCEUX with an earlier displayed
axe and completed ending.

## Fixed source screen

Use the two archived E093 observation files pinned by SHA-256 in
`model.py`. Check consecutive flat-floor updates against E017's existing
ground movement model and the integer camera recurrence. Read all
qualifying grounded normal states after frames 16508 and 16509,
with X3453–3455.9375, camera 3342 or 3343, running flag 40,
raw speed 0–13, collision mask 255 and no side timer or scroll
lock. Require observed relative X112, ensuring the camera has
no pre-existing extra pixel on these branches. Dedupe by the
modeled state and frame. Each start retains source run, trial and
exact original movie prefix.

Try all sixteen combinations of the four horizontal inputs,
B and Down, through 16518. No A or menu inputs are included in
this flat-ground screen. Reject X outside 3453–3455.9375 and
record the first modeled camera step to at least 3345. Merge
identical movement and camera states within a layer. This is
an arithmetic screen, with a ceiling of six million transitions
and no emulator trials. It does not simulate the level parser.
Keep up to 24 earliest useful move sequences for original-start
controller tests. The actual launch and pipe return require a
separately frozen input definition if the first crossing qualifies.

```sh
python3 experiments/E106-eight-four-repeated-recross/model.py
```

Raw reports, trial dumps and unselected movies stay in
`local/experiments/E106/`. All emulator work changes only
controller 1 inputs in the unmodified original NES game.

## Replay the modeled crossings

The arithmetic matches 2,451 observed grounded updates. Across
105 distinct starts and 1,884,144 transitions, 191 modeled first
camera hits qualify. The earliest is 16515, at X3455 and raw +1.
Replay the first 24 reported paths to check actual destination
2/0 and horizontal motion. The source archive is pinned for each
exact movie and controller 2 and command bytes must match R000.

For each path, compactly replay the recorded prefix from the
common branch after 16440 and use the modeled masks from its
selected starting pose. Compare the exact ground sequence with
a one-frame A added on the third-to-last, penultimate or last
modeled update, or a fresh Left+B+A on the next update. Hold
Left+B after the edited crossing through 16543. This permits a
different-height return without asserting that the ground model
applies to any edited jump. Run 120 changed histories, the
automatic R000 and a restoration check, at most 29,006 advances.
Record camera 3345, actual destination, and first grounded
loaded return at raw left speed 25–40. A distinct loaded
path earns a defined jump and pipe continuation.

```sh
python3 experiments/E106-eight-four-repeated-recross/replay.py --check
python3 experiments/E106-eight-four-repeated-recross/replay.py
```

## Carry the measured crossing to the water pipe

Ninety-two changed histories load water. Sixteen load it on
16515, including grounded X3455 and actual jumps at X3455 or
nearby. Eight reach running ground on 16536, four frames after
R000. The earliest ground and the furthest-left later ground
are different controller histories.

Use `m01-cross`, `m02-after` and `m23-third` through 16532.
They give two earliest running-ground routes and the furthest
west running-ground route on 16537. For each, use Left+B
through the return. Try a fresh A on 16533–16539 with A held
four to eight updates. For a launch after 16533, optionally
replace the preceding update with Right+B. For 16533 use either
Left+B+A or Left+A so the prefix through 16532 stays exact.
Try first Down on 16548, 16550 or 16552 and hold Down alone
through 16560. The 630 changed inputs share the original-start
branch after 16440 and run through 16750, at most 212,360 native
updates with controls. Observe correct room loading, floor
state, pipe entry and playable water. Keep the verified
grounded recross and best actual pipe return for independent
original-start FCEUX playback.

```sh
python3 experiments/E106-eight-four-repeated-recross/returning.py --check
python3 experiments/E106-eight-four-repeated-recross/returning.py
```

## Verified outcome

Pinned FCEUX confirms two re-crossings of X3455 in the
[grounded movie](candidates/grounded-recross.fm2). On both
16512 and 16515 Mario moves from X3454.9375 to X3455.0.
The camera advances 3343→3344 and then 3344→3345. On the second
step the parser loads destination 2/0. From 16508 through that
load the largest X is 3455.0625. R000 loads at X3457 on the
same frame. The extra scroll is a verified position change.

Of the 630 return histories, nine enter the correct pipe on
16554 and reach playable water on 16724, five frames after
R000. The selected [recross and return](candidates/recross-and-return.fm2)
finishes its second re-cross on 16516 while airborne. It
grounds at running speed on 16536 and jumps again on 16537.
At the 16548 deadline it is at X3417.125/Y80, airborne and
12.1875 pixels east of the latest legal entry subpixel.
The pinned original-start replay confirms its actual pipe
entry and five-frame delay through the transition. Both
FCEUX replays agree on all 1,288 compared native field values.

The [compact evidence](evidence.json) pins the arithmetic
screen, both native runs and both original-start replays.
The 750 changed controller histories gain no playable
water or calibrated finish time. R000 remains the
verified benchmark.

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 experiments/E017-acceleration-physics/physics/trace.py --movie experiments/E106-eight-four-repeated-recross/candidates/grounded-recross.fm2 --out local/experiments/E106/fceux-ground-001 --start 16507 --end 16543
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 experiments/E017-acceleration-physics/physics/trace.py --movie experiments/E106-eight-four-repeated-recross/candidates/recross-and-return.fm2 --out local/experiments/E106/fceux-return-001 --start 16508 --end 16750
python3 experiments/E106-eight-four-repeated-recross/catalog.py
```
