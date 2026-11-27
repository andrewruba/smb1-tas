# E128 · Vary steering before the 4-2 clip corner

E122 enters the correct source pipe on 7161, the World 8
pipe on 7711, and starts playable 8-1 on 7933. To test the
suspected earlier World 8 timing boundary, aim for the source
pipe on 7160 and measure the actual 8-1 transition. R000's
verified finish is 17,868 displayed frames.

## Source and starting observation

Use E122's original-start [wider approach](../E122-four-two-facing-clip-exit/candidates/wider-approach.fm2)
through 6782. Mario is X459.5/Y133 with raw speed 27,
facing left and moving right, left direction masked, and
camera 347. The measured route coasts on 6783, applies
Right through 6789, stops at X472.6875/Y118 on 6789, and
uses inward corrections through its 6796 floor at
X479.5625/Y128, camera 361. Its upper-floor support on
6814 is X495.5/Y112, raw 24, camera 362. The full approach
at 7152 is X1335.4375. Under the known ordinary pipe timing,
an entry on 7160 needs X1336.625 on 7152 and at least 132
integer pixels of camera separation.

The verified source `JumpSwimSub`, `DoFootCheck`,
`DoPlayerSideCheck`, `ImpedePlayerMove` and `ScrollHandler`
make the first contact depend on the incoming X, Y and
direction. More rightward movement can reach the same stop
farther east or hit a wall earlier and lose horizontal speed.
It can also scroll the camera before it is held. E121 and
E124 varied named steering patterns and turn timings. This
test isolates the six late steering updates with independent
directions and the wider route's original jump hold.

## Fixed controller screen

From the starting state through 6782, independently use
neutral, Left, Right, or Left+Right on 6783–6788. Preserve
the parent A/B/Up/Down bits, all other input rows, original
commands and controller 2. Keep the wider route's existing
recovery from 6789 through 6814. Split the 4,096 input
sequences into eight batches of 512 with one direct and one
restored control each. One configured sequence duplicates
its parent. Maximum native advances are 185,840 across the
eight batches. Record first stop, first clip floor, upper
floor support, raw speed, camera and force. An approach
that could carry a useful lead at the needed separation
earns an independent replay and a separate continuation
through the actual source pipe and World 8 transition.

```sh
for group in 0 1 2 3 4 5 6 7; do
  python3 experiments/E128-four-two-clip-steering/steer.py "$group"
done
```

Exhaustive traces and unselected movies stay in ignored
`local/experiments/E128/`.

## Earlier braking and a faster corner approach

The first screen matches the wider parent. The floor trace
shows why advancing directly from 6782 is difficult. When
Mario is at Y121 on 6786, the right probe at X+13/Y+24 can
hit the X480 block if integer X reaches 467. The parent is
already at X466.9375 with raw speed 32. On 6787 its side
sample clears above the block. Braking earlier and returning
to Right sooner could approach the 6786 limit with higher
speed. A longer A hold can also change the height of the
right probe. Test actual contacts before inferring recovery.

Use the same original-start movie through 6772. Start the
existing jump on 6773. Before braking, hold Right+B or B
alone for zero to three updates. Use Left+B for six to
nine updates, then Right+B through 6789. Independently
replace one update from 6778–6788 with B alone or keep the
schedule. Hold A for 11–14 updates in separate batches.
Use the inherited recovery beginning on 6790, and observe
the stable floor through 6820. Deduplication gives 315 input
histories per hold. With direct and restored parent controls,
the four batches use at most 87,952 native advances. A more
advanced live foothold with adequate
separation earns an original-start replay and a separately
defined transfer to the source approach.

```sh
for hold in 11 12 13 14; do
  python3 experiments/E128-four-two-clip-steering/brake.py "$hold"
done
```

Eight steering batches completed with one passing restored control
each. The changed input histories produced 4,095 first stops,
3,000 clip floors on 6796, and 3,000 upper floors on 6814.
Of these, 159 upper floors kept at least 132 integer pixels of
camera separation. The best changed history tied the wider
parent at X495.5/Y112, raw 24 and separation 133 on 6814.

All 1,260 changed earlier-brake histories and four restored
controls completed. The screen yielded 32 clip floors on 6796
and 101 upper floors, 32 on 6814 and 69 on 6818. The most
advanced qualifying floor was X495.3125/Y112 on 6814 with
raw 24 and separation 132. The furthest floor contact on
6818 was X508.8125 with separation 112. The tested inputs
supplied no earlier usable upper-floor support. The checked
batch counts and selected states are in [clip evidence](clip-evidence.json).

## Upper-shelf opening and downstream brick test

From the wider movie on 6703, hold Right+B throughout. Start a fresh
A on 6704 and hold it 19 through 23 updates. Observe uninterrupted
running through 6843. Five changed histories and the parent completed
with one restored control. All five stay on the shelf across the
first gap. The [19-update movie](candidates/upper-shelf-run.fm2) lands
at X340.5625/Y112 on 6733 and reaches X468.0625/Y112 on 6784,
clearing the X480 clip approach at running speed. Original-start
pinned FCEUX reproduces X615.5625/Y112 and camera 503 on 6843.
That is a same-frame lead of 52.5625 pixels over E122 with 112
integer pixels of camera separation.

Continuous Right+B beyond 6843 meets three Goombas near X665.
From the 19-update movie, a 112-history scout varied the fresh-A
frame from 6853 to 6860 and the hold between 1–6 or 8 updates.
Each hop ran with Right+B, either continuously or with Left+B on
6904–6908 and 6926. A one-update A tap on 6853 clears the group
and keeps running speed to the shelf edge on 6903. The five-update
brake keeps Mario below the first floating strip at X800. The
[selected lower launch](candidates/lower-launch.fm2) is grounded
on 6926 at X821.5/Y176 with raw speed 40, facing left, with 112
integer pixels of camera separation.

The second strip begins at X864/Y144 and has air beneath it.
`DoFootCheck` can still stop horizontal movement on a low landing
sample. `ImpedePlayerMove` can reset the side timer, which holds
the camera in `ScrollHandler`. Test whether a fresh jump at the
lower launch can use these contacts to increase separation while
retaining the lead. Hold A on 6927 for 10–13 updates in separate
batches. Independently vary zero to two B-only updates, four to eight
Left+B updates, zero to two middle B-only updates, and Right+B
thereafter. Add an optional B-only update on 6941, 6942 or 6943.
Include continuous Right+B and the same running jump without braking.
Observe first brick stop, landing on top of the strip, and live
position and separation through 6982. Only contact states with enough
remaining lead and separation justify carrying the inputs to the
source-pipe deadline.

```sh
for hold in 10 11 12 13; do
  python3 experiments/E128-four-two-clip-steering/second_edge.py "$hold"
done
```

The four second-edge batches completed with 728 changed histories
and four passing restored controls. The best gap at 6982 was
122 integer pixels. With a ten-update hold, the strongest of
these reached X907.9375/Y176 with raw 40 on 6982. The unbraked
13-update jump reached X915.8125/Y113 with raw 40 and 121 pixels.

A separate 24-history contact scout varied when to release a
targeted low contact with the X864 strip. In the [selected
movie](candidates/thin-strip-contact.fm2), hold B throughout and
A on 6927–6937. Use no horizontal direction on 6927, Left on
6928–6933, neutral on 6934–6935, Right on 6936–6941, neutral on
6942, Right on 6943, Left on 6944, neutral on 6945–6950, and
Right on 6951–6979. The first collision at X857.4375/Y118
is on 6943. Inward foot corrections reach X863.375 on 6949.
Two side corrections extend the hold and reach X865.375 on
6951. The resulting running route has 131 pixels of separation
at X900/Y176 and raw speed 34 on 6979. Even with immediate
full running speed thereafter, its 7152 projection is X1332.5.

After floor contact on 6962, `OnGroundStateSub` updates facing
from the horizontal input, and `ImposeFriction` gives Right
priority if both directions are available. `X_Physics` doubles
acceleration when the cached facing and moving directions differ.
The exact effect also depends on the running speed cap. Starting
from the selected contact movie after 6962, independently choose
Right+B or Left+Right+B on each of the next eight updates. Keep
Right+B on the remaining updates through 6979. Test the 255
changed inputs and the restored parent. Compare position, raw
speed, and camera separation on the lower floor.

```sh
python3 experiments/E128-four-two-clip-steering/acceleration.py
```

All 255 changed recovery histories reached the lower floor and
the restoration passed. Four consecutive Left+Right+B updates
on 6963–6966 gave the greatest position. The [recovery
movie](candidates/thin-strip-recovery.fm2) reached X902.5625/Y176
at raw 36 on 6979, 2.5625 pixels ahead of the original contact
with the same 131 pixels of camera separation. Even immediate
cap through 7152 projects X1335.0625, 1.5625 below the position
required by the ordinary pipe approach. The [shelf evidence](shelf-evidence.json)
checks all four selected original-start FCEUX replays and their
overlap with the corresponding native outputs. In these movies,
the observation horizon ends before the inherited inputs matter.
