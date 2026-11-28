# E189 · Change steering on the first fish-room hop in 8-4

R000 takes control on 16354, reaches running speed 40 at X3165.75 on
16386 and first grounds on the next high pipe on 16422. It enters the
water pipe on 16549 and reaches playable water on 16719. To earn a
timed continuation, a changed startup needs a surviving position lead or
an earlier usable high-pipe landing. A time gain requires earlier actual
water control and the earlier displayed axe and ending from power-on.

## Starting evidence

The motion reset at 16354 has the same horizontal tuple used in E108's
independent dry movement envelope. After 32 updates the ordinary relaxed
upper bound of X3167.3125 leaves 1.5625 pixels beyond R000's position.
[E083](../E083-eight-four-fish-startup/README.md) tested different first
jumps and several prescribed controls. Its small-hop family used
continuous Right during the initial airtime except for a designated
pulse on 16371. Its best corrected inputs tie the R000 timing. This
test varies the directions and coast order while preserving the first
jump's exact vertical launch.

R000 uses Left+Right on 16355, starts the first short jump on 16356,
lands on 16376 at X3145.6875 and raw speed 24, then prepares a second
jump on 16379. On the update just before that jump his left foot still
touches the last pixel of the decorative pipe at X3148.9375. A slightly
farther right arrival can miss that second launch. A different Right/Left/coast
order may supply a better subpixel or force on the last support without
losing the running jump. `CheckForJumping`, `OnGroundStateSub`,
`JumpSwimSub` and `X_Physics` establish this order in the verified PRG0
source. Actual support, jump and the next high pipe require playback.

## Bounded controller comparison

Use the exact R000 prefix through 16356. On 16357–16376 release A and
independently use neutral, Right or Left in the modeled first hop.
Left+Right has the same rightward movement calculation as Right here.
Restrict modeled X to the ordinary start-pipe foot range of 3108 through
3148.9375 and use the observed landing update. On 16377–16378 test all
ordinary combinations of Left, Right, B, Up and Down when the second
jump is delayed. Try a fresh A on 16377, 16378 or 16379 with the same
button options. From the update after the second takeoff, model steady
Right through 16386. Keep exact X and the full horizontal movement tuple
in each first-hop and grounded layer. Check the calculation against the
30 archived R000 movement updates through 16386.

The arithmetic retains prefixes that could reach X3164.75 with the 2.5
pixel cap and an optimistic two raw speed units per remaining update.
Its limit is 20 million movement updates and 400,000 retained states
in a layer. A limit hit leaves the comparison incomplete. The model
covers the fixed first hop and exact horizontal updates with ordinary
terrain, and grants the second takeoff and unobstructed flight. For up to
24 strongest distinct launch predictions, use Right+A for a total A
hold of 26, 30 or 34 updates including the chosen launch input. Continue
Right+B through 16449. There are at most 72 native controller schedules,
the direct and restoration controls, and 23,238 native frame advances.
Preserve original reset commands and controller 2.

Compare the first Y144 landing, accepted fresh jump, actual X and speed
on 16386, the first live high-pipe support at Y96, and position on 16449.
Verify the leading live route from the original start in pinned FCEUX.
A viable lead earns a separately defined camera and water return test.
Generated files and unselected movies stay under ignored
`local/experiments/E189/`.

```sh
python3 experiments/E189-eight-four-fish-startup-steering/start.py check
python3 experiments/E189-eight-four-fish-startup-steering/start.py screen
python3 experiments/E189-eight-four-fish-startup-steering/start.py play
```

## Verified outcome

The arithmetic completes 124,818 modeled updates and retains 19 launch
profiles within one pixel of the running checkpoint. Its best endpoint
reproduces R000's last supported X3148.9375 and running position X3165.75.
All 57 native schedules complete and agree with their projected X and
full horizontal motion on 16386, including the three earlier 16378
launch profiles. One of those earlier launches briefly leads by 7/16
pixel on 16380. No schedule leads at the 16386 running checkpoint or
the 16449 outbound-floor handoff. Thirty-five changed movies land on
the high pipe and the earliest support remains 16422.

The [closest route with changed first-hop steering](candidates/earlier-coast.fm2)
coasts on 16370 and restores Right on 16371. It lands on the starting
pipe at X3145.5625 on 16376, starts the second jump at the usual update,
and reaches X3165.625 at raw 40 on 16386. It lands on the high pipe on
16422 and reaches the outbound floor on 16449 at X3323.125, still
1/8 pixel behind R000. Pinned original-start FCEUX 2.8.0 matches all
75 native full-RAM samples on 16375–16449. The comparison stops at this
handoff. No changed route earns a camera or water continuation.

[Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E189-eight-four-fish-startup-steering/candidates/earlier-coast.fm2 \
  --out local/experiments/E189/fceux-earlier-coast-001 --start 16375 --end 16449
python3 experiments/E189-eight-four-fish-startup-steering/catalog.py \
  | diff -u experiments/E189-eight-four-fish-startup-steering/evidence.json -
```
