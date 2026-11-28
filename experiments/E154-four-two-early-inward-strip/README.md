# E154 · Turn inward from the earlier 4-2 brick side contact

R000 finishes in 17,868 displayed frames. The closest
verified 4-2 route enters the correct source pipe on 7161
and playable 8-1 on 7933. A correct entry by 7160 may put
the World 8 pipe on 7710 and playable 8-1 on 7912. Measure
both actual transitions and the full finish for a qualifying route.

## Earlier stop with the right foot still inside

E151's saved route stops at X856.9375/Y118 on 6941, with
camera 745 and still moving right. Left+B on 6942 turns
the first invalid-foot response east. B alone preserves that
direction until the last eastward side response on 6949.
The fastest saved camera hold reaches X876.6875 on 6964,
5/16 pixel short of 132 integer pixels of separation.

The faster unbraked approach should reach the side at
X853.0625 before correction on 6938 and X852.0625 afterward.
That plants the right foot at the start of the X864 strip.
In the 11-update A family, the side is clear on 6939–6940
and the first descending foot check follows on 6941. With an
appropriately phased small Left input, the foot could still
sample the strip on that update while Mario moves left. In
`DoFootCheck` and `ImpedePlayerMove`, this changes the first
downward response to an eastward correction and refreshes
the 16-update camera hold. Measure whether the earlier and
more western starting position actually improves separation
while retaining enough progress to continue in time.

## Bounded test

Replay the original-start E130 `fast-descent.fm2` through
6921 at X810.5625/Y176 and raw speed 40. Run right and jump
on 6925, holding A for 10, 11 or 12 updates. Use no grounded
preparation or one Left+B on 6922, 6923 or 6924. Use no air
coast or one B-only update on 6926–6936, retaining A as
scheduled. On 6939, 6940 or 6941 press Left+B once and use
B alone on the other updates from 6939 until the Right+B
restart on 6949 or 6950. Use the E151 floor boost of
Left+Right+B on 6961–6964 and Right+B otherwise. Preserve
controller 2 and original movie commands.

Evaluate 864 changed histories and one parent comparison
through 6982. Observe first contact, inward movement, the
last camera hold and whether Mario reaches 132 pixels of
integer separation at a live running position. The optimistic
ordinary continuation needs X911.625 on 6982. If the two
conditions coincide, test the next gap and actual pipe entry
in a separately defined stage. Exhaustive data stay in
ignored `local/experiments/E154/`.

```sh
python3 experiments/E154-four-two-early-inward-strip/entry.py
```

## Verified early foot response

All 864 histories stop against the side on 6938. There are
24 first inward responses on 6941, an update earlier than the
selected E151 route. Pinned FCEUX matches all 32 shared game
RAM observations for the [early response](candidates/early-response.fm2).
It stops at X852.0625 on 6938, takes Left+B on 6941 and
reaches X853/Y118 with camera 741. Six subsequent eastward
foot checks reach X859 on 6947. On 6948 the left side needs
X862 to overlap the strip. Mario remains west of that probe
and the opposite side pushes him back. The best measured
position when the camera hold ends is X860.5625/camera 741.
No changed history reaches X911.625 on 6982.

## Launch one update earlier from the faster floor

E128's earlier 6924 jump began from X814.4375 and came up
1/8 pixel short of the later left-side probe. This experiment's
floor start can carry a projected X815.5625 into that launch.
Unbraked speed should keep the first side probe just outside
the strip on 6937. The earlier fall can then place the first
foot stop near X857 on 6940. A few more pixels at first contact
could carry across X862 while the side is still adjacent.
Camera position may also advance, so score actual separation.

Use the same 6921 start and A holds of 10–12 updates, but
launch on 6924. Use no grounded preparation or one Left+B
on 6922 or 6923. Use no air coast or one B-only update on
6925–6935, retaining A as scheduled. Press Left+B on 6941
or 6942 and coast with B until Right+B resumes on 6948–6950.
Move the four-update floor boost one update earlier to 6960.
The 648 changed histories and one comparison end on 6982.
Measure the follow-on side contacts, separation and the two
continuation gates from the first batch.

```sh
python3 experiments/E154-four-two-early-inward-strip/entry.py --launch 6924
```

The 648 earlier-launch histories complete with 216 inward
responses. The [selected launch](candidates/earlier-launch.fm2)
stops on 6940 and makes six eastward foot corrections followed
by two side corrections. It reaches X864.9375/Y134 on 6948.
That is one update earlier and 1/8 pixel farther east than
E151's last correction, with the camera one pixel farther
east as well. At the last held update, 6963, its position is
X876.6875 with camera 746. The required X is 878 at this
camera. It reaches X916.625 at raw speed 40 on 6982 with
130 integer pixels of separation. No continuation qualifies.

The flat-floor model matches ten original-start FCEUX
updates and checks all directional and B combinations,
including the grounded Up and Down filter choices, until the
camera resumes. It explores 352,384 transitions from 60
distinct measured lower-floor starts. The best modeled
hold ties X876.6875 with camera 746. This screen covers
ordinary grounded movement without a new contact or jump.

Pinned FCEUX 2.8.0 matches all 32 shared full game RAM
observations for each selected movie. Across the two
batches and the model no route earns a source-pipe trial.
The experiment establishes a different approach and earlier
side response. No earlier 8-1 split or displayed finish was
measured. [Compact evidence](evidence.json) · [Results](results.csv)

```sh
python3 experiments/E154-four-two-early-inward-strip/floor.py
```
