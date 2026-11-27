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
