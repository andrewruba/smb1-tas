# E377 · Bound direct jumps from the earlier 4-2 warp-room stairs

E122 and E311 take the World 8 pipe on 7711 and start playable
8-1 on 7933. An equivalent World 8 latch by 7710 can start
playable 8-1 on 7912. A useful direct stair route first needs the
X766 inner side, live entry into the chamber at X784 or farther
east, and warp control 6. Score actual playable 8-1 and the
calibrated displayed axe in pinned original-start FCEUX.

## Starting states and hypothesis

E347 covers one dry jump from the Y64 stair. E252 confirms
X759.375/Y48 and E376 separately follows the Y48 reland family.
The loaded staircase also supplies Y80, Y96 and Y112 supports.
An earlier launch could line up the Y37–39 phase farther east
while the roof side is above the side probe. E072 gives a finite
input comparison near the Y96 approach and leaves other holds
and lower support classes open.

Check the retained original-start E310 four-tap movie, including
its Y128 support on 7510, Y96 support on 7522 and Y64 support on
7534. Use the E025 map and its pinned full-RAM observations to
check the actual top rows and side order. E072's original approach
also supplies X702.0625/Y96 at speed 40 on 7526. Treat an
unobserved launch pose as a granted state in the bound.

## Verification bounds

1. Check the movie and trace hashes for the staircase and
   preexisting shallow contacts. Verify the loaded stepped
   terrain, wall, player head and small feet, and the order that
   commits a shallow landing before either side. Use the actual
   friction and gravity tables. Derive the cap-approach launch
   ceiling from each exposed next step. On Y80, Y96 and Y112,
   the approaching east face starts at player X723, X707 and X691,
   respectively. Grant the cap while still west of that face.
   Also compare a farther-east support with nonpositive raw speed.
   Grant all positions up to one sixteenth before that step's
   inward probe, X734, X718 and X702. Charge only ordinary
   acceleration from raw zero there. Check whether an ordinary
   first arrival from the west could already pass that inward
   probe. Record any start outside the checked scope explicitly.
2. Calculate the three dry classes with A held 1–32 updates for
   each of Y80, Y96 and Y112. Each vertical sequence lasts at
   most 64 updates, for a maximum of 18,432 vertical checks.
   Include the maximum positive air pace for each class and
   timing of the first possible head sample. If a head bonk
   could be useful, report it as an unclosed scope and keep
   the specific launch and obstacle that would need a new test.
3. Separate arcs that miss an earlier descending Y32–36 roof
   support from arcs with an apex in Y37–39 or deeper. Use an
   optimistic raw-40 crossing onto the foot, sign-compatible
   one-pixel corrections, and the slowest admissible descent
   for any deliberately generalized contact. For a Y37–39
   apex, compare the retained vertical dates against the
   full-speed reach of each launch class before the Y40 side
   activates and at the first nonascending foot sample.
   Verify that withdrawing from the deep foot or dropping to a
   preceding support does not invalidate a stated entry bound.
   Record the best X at the first ordinary Y48 side sample,
   with X766 as the next-test threshold. Allow at most 100,000
   represented approach and geometry calculations. An
   unavailable terrain sample or a deeper support needing a
   second fresh jump remains outside this single-launch scope.
4. If the granted envelope reaches X766, retain the exact
   class, launch range and vertical dates and define an
   independently bounded controller comparison before trying
   changed inputs. If it misses, document the deficit from
   pinned observations and the reproducible calculation.
   Leave all existing controller movies unchanged and keep
   any raw evidence under ignored `local/experiments/E377/`.

## Result

The E310 and E025 original-start traces verify their lower
supports and **80 loaded tiles**. The pinned E252 shallow
control reaches X760.3125/Y47 on 7559 and X759.375/Y48 on
7560. The geometry reproduces the small-player head at X+8/Y+18,
feet at X+3 or X+12/Y+32, and sides at X+2 or X+13/Y+24.

At each lower stair, the ground side check resets a positive
raw speed once the right probe enters the next stair while
the left probe is still in air. This separates the two start
allowances. The cap-preserving group can start at the last
sixteenth before the right-side threshold. The farther-east
group gets the last sixteenth before the inward side and
immediate east acceleration from raw zero.

| Support | Farther east at raw cap | Farther east at raw zero |
| --- | ---: | ---: |
| Y80 | X722.9375 | X733.9375 |
| Y96 | X706.9375 | X717.9375 |
| Y112 | X690.9375 | X701.9375 |

Both feet would already be inside the next stair's body
at its inward threshold. A launch from such a foothold
requires an earlier body entry, outside the exposed-stair
start being checked here.

The comparison completes **288** profiles in **11,961**
vertical updates and **23,922** represented approach checks.
None reaches a head obstruction while rising. The immediate
next stair's top is already below the head probe on the
first rising update. Farther steps are too far east while
the head is low enough to reach them.

For arcs that rise above Y37, the first descending Y32–36
sample has to miss the roof from west of X756 to avoid Y32
support. The first deep foot can then reach X758.4375 before
the west correction and X757.4375 afterward. Allow eight
further inward corrections and two raw speed units on the
first shallow update. The resulting side sample is at most
**X765.5625**, 7/16 pixel west of X766. The same ceiling
applies if the right side starts blocking before the deep
foot. That route starts its inward corrections one pixel
farther west but receives all nine. A withdrawal from the
deep-foot band restarts farther west with fewer updates.

Three near-apex profiles reach the roof-side threshold in
the Y37–39 window. Each first enters the foot range from
the west while descending. Its actual depth sequence gives
fewer corrections than the generous nine-sample envelope.

| Profile | Latest possible first Y48 side sample |
| --- | ---: |
| Y80 running, five A updates | X762.5625 |
| Y80 farther-east start, walking, eight A updates | X764.5625 |
| Y112 running, twenty A updates | X762.5625 |

The running and standing rises finish within 32 held
updates. Holding longer in the walking class still rises
above Y37 from Y80 and Y96, so the earlier shallow-sample
argument applies. From Y112 even a full walking rise
ends no higher than Y41, so the outer side remains active.

No admitted single-launch path reaches X766, and no new
controller history qualifies. A newly established start
inside a lower stair's body or a separate later relaunch
would require its own comparison.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E377-four-two-lower-stair-direct-jump/direct.py \
  | diff -u experiments/E377-four-two-lower-stair-direct-jump/evidence.json -
```
