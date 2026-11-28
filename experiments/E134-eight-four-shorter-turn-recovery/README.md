# E134 · Recover leftward running speed after a shorter 8-4 turn hop

The world 8-4 water pipe opens on 16549 in R000, with control
on 16719 and the displayed axe on 17,868. An earlier actual
pipe latch may gain one displayed frame. Measure the real water
split and then the complete original-start finish and ending.

## Setup and bounded motion model

[E133](../E133-eight-four-airborne-camera-recross/README.md)
uses a three-update A hold and loads water while airborne,
but its best floor pose on 16530 is still too far east and
too slow for the 16548 gate. Test a shorter first hop so
Mario can regain running speed on the floor before the
return jump.

The pinned [one-update anchor](candidates/one-update-anchor.fm2)
grounds from the outbound jump on 16501 at X3445.5625/Y128,
camera 3333, raw speed 20, force 184 and facing left. A on
16502 followed by continuous Left returns to the floor on
16525 at X3448.75/Y128, raw −10, camera 3340. A slightly
later takeoff with Left+Right preparation starts with facing
3 and retains doubled acceleration after shifting west. An
earlier load during any of these arcs may leave additional
grounded updates for a running restart.

From the exact anchor through 16501, test A for one update
beginning 16502, 16503 or 16504. For the middle case use
Left+Right on 16502. For the later case use Left on 16502
and Left+Right on 16503. During each jump test all four
horizontal masks. After the modeled landing, test all eight
Left, Right and B combinations through 16532. The A profiles
are fixed and launch cache must be 16–24. The early control
gives floor 23 updates after takeoff. Verify the stage
assumptions and camera arithmetic against pinned observations,
then verify actual ground and destination in native replay.

Allow at most one million distinct states per layer and 30
million transitions per takeoff. At each step discard states
farther than eight pixels from the right edge of the mouth
even under ideal horizontal motion through 16548. The relaxed
bound grants a two-unit increase in left speed, the raw 24
cap drop from positive running speed, and a free skid below
raw magnitude 11. It also grants a valid final landing and
Down. It applies to ordinary movement and excludes any
additional horizontal correction from terrain or an actor.

At 16532 score the loaded poses, check raw left speed 25 as
a prerequisite for the high jump, and retain at most eight
leaders per launch for native playback. A state passing the
optimistic mouth bound with the correct destination earns a
separately defined continuation through actual pipe entry.
Preserve original commands and controller 2. Keep exhaustive
files under ignored `local/experiments/E134/`.
