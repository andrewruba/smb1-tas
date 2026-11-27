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
