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
checks the selected original-start FCEUX replays and their
overlap with the corresponding native outputs. In these movies,
the observation horizon ends before the inherited inputs matter.

## Earlier contacts and lift transfer

A 160-history scout moved the second-brick takeoff back to
6925 or 6926. The selected 6925 path and a four-update
simultaneous-direction pulse reached running speed by 6984.
Two jumps, Right+B+A on 6978–6986 and 7011–7017, transfer this
route onto and off the gap's lift. The [lift movie](candidates/early-lift-crossing.fm2)
reaches X1072.25/Y176 on 7045 at raw 40, camera 941 and
integer separation 131. That is 3.125 pixels ahead of the
ordinary cap projection needed from this checkpoint. The
lift screen had 567 changed histories, 531 of which met the
position threshold, including 469 grounded on the far floor.
None also reached 132 pixels of separation. Pinned original-start
FCEUX matches the selected native lift path through 7045.

The upper shelf itself permits a left-facing setup before
the drop. Left+B on 6903–6905, B alone on 6906, then Right+B
through 6923 yields a [grounded X814.4375/Y176 start](candidates/earliest-lower-launch.fm2)
with raw 40, force 68, and left facing on 6923. Among 484
native approach histories, a fresh A on 6924 held for 11
updates with Right+B stops at X855.9375/Y118 on 6940,
with force 140 and camera 744. A twelve-update hold lands
on top at running speed. The eleven-update arc gives a
distinct earlier camera hold with the lower recovery open.

From the 6923 setup test fresh A on 6924 or 6925, held eleven
updates. On the later launch use B alone on 6924 and two
initial Right+B+A updates. Vary the consecutive initial
B-only coast through the estimated stop update, keeping A
as specified. The airborne capped motion code keeps speed
without a direction and skips friction, permitting different
force at the first stop. Try Left+B one update after the
estimated stop, then restart Right+B six to nine updates
after the stop. On the lower floor try no simultaneous
directions or a pulse of two to five updates beginning 36
updates after launch. The screen has 680 configured histories
and two restored controls. Compare running speed, integer
separation, and the cap projection on 6978 before moving a
selected history across the lift.

```sh
for launch in 6924 6925; do
  python3 experiments/E128-four-two-clip-steering/early_edge.py "$launch"
done
```

The earlier contact tests completed all 680 changed histories
and both restored controls. The 6924 launch reached X900.125
on 6978 at raw speed 38 with 126 pixels of separation. The
closest 6940 stop permits six inward foot moves. Mario is
still X861.875 when the lowest foot contact ends. The subsequent
left side probe is one pixel west of the strip, so it cannot
continue the inward correction. The tested 6925 setups reached
at most 122 pixels of separation. The earlier facing setup
therefore has a different contact, but trails the lift movie's
camera separation. The stock 6925 contact approaches that kept
the side probe alive still fell at least a quarter pixel short
of an additional camera pixel before the timer ended.

The separated upper path was tested independently. There were
1,440 approaches to the first floating brick pair and 1,144
continuations to the second strip. The strongest upper path
reaches X927/Y123 on 6982 at raw 40 with 121 integer pixels of
camera separation. The largest second-strip offset at that
checkpoint is 131 at X885.8125 and raw 34. The tested upper
paths supplied no state with both adequate position and separation.

## Source pipe and destination check

Two 360-history transfers from the lift test a first jump on
7061–7064 with a 23, 25, 26, 27 or 29 update hold, followed by
a second jump on 7098–7103 with a 17, 18 or 20 update hold.
Use Right+B between jumps and Left+B one update before the
second jump. The two starting movies differ at the gap exit.
The faster grounded lift exit leaves a Piranha at the source pipe.
The vine-bearing exit uses Right+B+A on 6978–6985 and
7003–7022. The X1024 vine is active on 7024 and begins growing
on 7025. In that
movie, the vine and enemy-slot timing leave the source pipe
without the X1352 Piranha.

The [plant-free approach](candidates/plant-free-approach.fm2)
jumps on 7063 and 7101 for 27 and 20 updates. Pinned FCEUX
places it at X1339.6875/Y128 on 7152, raw 40 and camera 1208.
It is 4.25 pixels ahead of E122's wider approach at that update
and has 131 pixels of integer separation.

The ground-motion model supplied 16 representative Down pulses
that reach the mouth with camera 1217, keeping different latch
frames, entry fractions and previous mouth positions. Both late
approaches replayed those pulses. The Piranha prevents the first
approach from reaching the mouth on the tested schedules. With
the plant absent, all 16 pulses latch, and all 16 load 66/8.
Seven switch on the latch update. Nine switch on the next update.
`HandlePipeEntry` runs before `EnemiesAndLoopsCore` on the latch
update. Enemy data parsing continues while `VerticalPipeEntry`
counts down, so an initial 47/0 latch can still change.

Pinned FCEUX confirms [the 7159 latch](candidates/early-latch-wrong-destination.fm2)
at X1348/Y128 and camera 1217 with 47/0, followed by 66/8 on 7160.
The separately replayed 7160 zero-scroll latch keeps camera 1217
through the descent and also loads 66/8. Both enter underground
at entrance 8. The tested route establishes a faster mouth
arrival, with no correct earlier warp-room or 8-1 transition.
The full-run record remains R000 at 17,868 displayed frames.
The bounded native configurations, unselected movies and traces
are under ignored `local/experiments/E128/`. The [shelf evidence](shelf-evidence.json)
pins all selected observations and the local-only zero-scroll witness.
