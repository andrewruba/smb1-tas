# E166 · Change the rising phase of the second 4-2 brick contact

R000 finishes in 17,868 displayed frames. E122's correct source-pipe
entry on 7161 reaches the World 8 pipe on 7711 and starts 8-1 on 7933.
A source latch by 7160 can test the earlier World 8 cutoff on 7710.
Verify actual destination 47/0, playable 8-1 and full-run timing for a
qualifying route.

## Setup and hypothesis

[SMBistic's top-brick submission](https://tasvideos.org/7110S) ties the
published time. [HappyLee's notes](https://tasvideos.org/2964S) describe
a faster brick approach that still missed the previous timing boundary.
E151 found another way to keep some of that forward pace while setting up
the correct pipe destination. Its recorded hold reaches X876.6875 at
camera 745 on 6964, **5/16 pixel short** of the next separation. E154
advances the contact a frame but also moves the camera a pixel farther
east. E163 reaches separation 132 with the slower walking-class jump
and misses the necessary X911.625 on 6982.

Test a brief A release and re-press during the original running jump.
`CheckForJumping` keeps ordinary airborne inputs from starting a new
jump. `JumpSwimSub` applies the lower rising force only when current
and previous A are both set while Mario is rising. A short release can
therefore change his vertical phase at the X864 strip without changing
the launch speed. `DoFootCheck` first tests the sign of vertical speed
and then the low position nibble. `ImpedePlayerMove` corrects one pixel
and resets the side timer. Change when the first nonnegative foot check
happens so the last inward correction can hold the camera one update
longer or leave Mario farther east. Test this in the emulator before
crediting a different contact or camera hold.

## Fixed controller screen

Use two pinned original-start prefixes through 6921. E151's
`held-camera.fm2` jumps on 6925 and E154's `earlier-launch.fm2` jumps on
6924. Both approach the strip from the full-speed lower floor.
Keep the launch input and the inherited recovery. Release A for one or
two updates beginning one through eight updates after launch. Resume A
for the rest of the hold, with zero to three extra A updates at the end.
Independently retain the original horizontal masks or omit both
directions on one of the first nine updates after takeoff. Include a
contiguous A control for each extension and direction choice. Preserve
controller 2, commands, and the inherited suffix. Run no more than 680
changed inputs per seed and two comparisons through 6982, for a combined
ceiling of 97,046 native advances.

Measure the first strip stop, inward corrections, lower landing, last
held-camera position, and live position on 6982. A continuation needs
132 integer pixels of separation, destination 47/0, and the position
required by the ordinary crossing, X911.625 on 6982. A stronger first
contact or close usable landing can justify a separate finite recovery.
Verify the most useful distinct controller routes from power-on in
pinned FCEUX. Keep raw observations under ignored `local/experiments/E166/`.

```sh
python3 experiments/E166-four-two-interrupted-strip-jump/scout.py --check
python3 experiments/E166-four-two-interrupted-strip-jump/scout.py held
python3 experiments/E166-four-two-interrupted-strip-jump/scout.py earlier
```

## Last rising updates

The initial two batches complete 1,358 changed inputs. Every interrupted
hold loses the old 131-pixel separation. Some remain underneath the strip
and cross it with about the normal 112-pixel separation. The last omission
in that screen started eight updates after launch. A later release leaves
more of the original rise intact before Mario reaches the face.

On the same two roots, start a one- or two-update release on launch update
9 or 10, then resume A. Extend the original endpoint by zero through five
updates. Require at least one actual resumed A update. Keep the same ten
horizontal options and exact recovery and compare against each parent.
This adds at most 240 changed histories per seed and two controls through
6982, with a combined ceiling of 43,366 native advances. Use the same
continuation and timing criteria.

```sh
python3 experiments/E166-four-two-interrupted-strip-jump/scout.py --late --check
python3 experiments/E166-four-two-interrupted-strip-jump/scout.py held --late
python3 experiments/E166-four-two-interrupted-strip-jump/scout.py earlier --late
```

## Verified result

All four native batches complete with one restoration comparison apiece.
The two late-release batches add 400 changed histories, bringing the total
to 1,758. The highest separation among interrupted holds on 6982 is 120
pixels. The early-release batches reach at most 113. No changed input
preserves enough separation for the earlier source-pipe continuation.

The [early-release movie](candidates/early-floor.fm2) clears the brick face
below the old stop and reaches X867.75/Y176 at raw speed 39 on 6944. It
lands 15 updates earlier than its E154 comparison, carrying only 112
pixels of separation, and falls into the later gap on the inherited
inputs. The [late-release movie](candidates/late-release.fm2) brings the
first stopped side contact to 6938 at X850.375/Y122. The later contact
refreshes the timer on 6947, and the route reaches X896.9375 at camera 776
on 6982. It still needs 12 more integer pixels of separation. Pinned
FCEUX matches all 82 overlapping game RAM observations for the two
movies from power-on.

No new pipe arrival or 8-1 transition was measured. The comparison covers
the two stock prefixes, one- and two-update interruptions, and the named
horizontal and recovery inputs. Run [`catalog.py`](catalog.py) to reproduce
the [compact evidence](evidence.json) from the local-only native and
FCEUX archives.
