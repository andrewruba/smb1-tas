# E206 · Check the intermediate 4-2 roof landing phases

R000 finishes in 17,868 displayed frames. E122 enters the World 8
pipe on 7711 and starts playable 8-1 on 7933. A correct entry by
7710 could catch the earlier 8-1 boundary. Any improvement requires
actual playable timing and a calibrated original-start finish.

## Starting state and hypothesis

E145 checks roof falls with retained Y fraction 248. E162 checks
fraction zero as the representative for 0 and 48. E162 also
observes the fractions 112, 136, 144, 192, 200, 216 and 240 after
earlier staircase jumps. Each of these has a measured setup at
frame 7620 with X942.0625, Y32, raw speed 40, force 148, warp
control 6 and falling force 144. An intermediate fraction may
change when the foot or side probe samples the roof without
losing a whole update on the eventual right-pipe landing.

The verified `LandPlyr` retains the position fraction after
clearing vertical speed and force. `ImposeGravity` carries it
into the next falling update. E145 matches the roof corner
physics against pinned clean falls and actual corrections. Use
that same movement and terrain comparison with the intermediate
fractions.

## Finite comparison

Use the first archived E162 scout trial matching each observed
fraction and the exact full-speed setup above. Find the E132
run-offs with the same complete horizontal movement fields on
7620. Combine only those directly matching roots with the new
fraction. Keep the original E162 jump timing through 7620 and
the selected E132 inputs through the first falling update if
exporting a witness. No added acceleration preparations are
part of this scope.

Group the nine fractions, including the two controls, by their
dry-fall foot and side rows, foot-snap nibble, and Y56 steering
cutoff until the last possible support update. Retain the
lowest numerical representative of a new group. Include 0
and 248 as the previously covered profiles, whether or not an
intermediate fraction shares their signature. For the modeled
departures that match frame 7620, test all four horizontal
directions before Y56 and sustained Left thereafter, as in
E145. End at first grounded contact or 7662. Keep at most
300,000 distinct states per update and five million transitions
per profile for the seven intermediate profiles. Reject a pose
whose optimistic leftward motion at up to two raw speed units
per update cannot reach X812.9375 by 7710.

If an intermediate profile has a distinct selected result,
replay its best clean landing and best contacted landing, up
to two total candidates, in native and pinned FCEUX from
power-on. Verify the same movement and fraction on 7620,
correct warp destination, and the actual first pipe support.
A passing position earns a separately defined latch test.
Keep full arithmetic logs and traces under ignored
`local/experiments/E206/`.

```sh
python3 experiments/E206-four-two-intermediate-roof-phase/falls.py check
python3 experiments/E206-four-two-intermediate-roof-phase/falls.py screen
python3 experiments/E206-four-two-intermediate-roof-phase/falls.py replay
```

## Result from the recorded departures

The nine exact archived fractions match 12 recorded horizontal
departures. Every matched run-off starts airborne at Y32 with
zero vertical speed and force. The independent E145 controls
pass again, including 28 clean movement updates and six
updates around actual side and foot corrections.

The seven intermediate fractions all share fraction 248's
collision profile through pipe height. They change some
displayed Y coordinates, while the foot and side rows,
foot-snap decisions, and first below-Y56 steering update
remain identical. The first valid snap also uses the same
Y128 boundary. Since E145's 248 comparison covers the matched
horizontal departures, no separate steering expansion or
emulator replay is triggered. Other takeoff heights and
nonzero starting vertical speeds remain outside this check.

The [compact evidence](evidence.json) records the profile
groups, the archived input roots, and validated comparison traces.
