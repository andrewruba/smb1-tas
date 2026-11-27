# E080 · Change the last staircase descent into the 1-1 flag base

## Hypothesis and objective

Parent record R000 reaches playable 1-2 at 2486 and finishes at 17,868 displayed
frames. [HappyLee reported a one-frame miss in 1-1](https://tasvideos.org/Forum/Topics/19992?CurrentPage=4&Highlight=467171#467456).
Locally, [E047](../E047-flag-moving-direction/README.md) verified a 1.125-pixel
castle-walk gain with moving direction 1 at the low flag grab. That candidate
still misses the preceding castle collision by 0.25 pixel and writes the six-tick
timer on 1817. The [earlier conditional write is 1816](../E054-route-prerequisite-audit/ending-clock/README.md),
with playable 1-2 at 2465 if the later transition follows its measured path.

E047's extra 5/16 pixel at the flag approach causes a right-foot landing on
the base on 1281 at Y160. It leaves the ordinary flag-lowering delay. E047's
source model exhausts horizontal masks for its original Y sequence, and its
one-frame modified jump with a fixed contact tail misses horizontal alignment.
This test changes the preceding stair leap and permits a different starting
height and descent phase before the first base contact. It includes running
off the last support without a second leap. A landing with the proper Y nibble
can support a fresh A press. A deeper sample can instead enter the horizontal
correction path, which uses the stored direction and the speed sign. A later
reset permits a different approach to the narrow shaft. These are game-code
possibilities whose controller reachability is the purpose of the test.

See `DoFootCheck`, `LandPlyr`, `DoPlayerSideCheck`, `HandleClimbing`,
`PutPlayerOnVine`, and `ImpedePlayerMove` in the pinned `prg.asm`. The thin
shaft checks the player X nibble 6–9 and then preserves X fraction and moving
direction while snapping integer X. The ordinary follow-up screen must check
castle clock, timer write, intended 1-2 readiness and actual downstream play.

## Fixed scouting batches

The [generator](scout.py) checks three complete exact movies before use. The
`stock` parent is R000, `phase` is E047's six-input force setup with moving
direction preserved at the grab, and `lead` is E047's earlier 5/16-pixel
advance with its ordinary-flag-delay witness. The branch is after 1212, where
the stock player is X2983.4375/Y64, grounded and moving right at raw speed 40.
The force-only parent shares that state. The earlier parent has its measured
fractional X lead. Use pinned native nesl and the unmodified Japan/USA PRG0 ROM.

For each parent, change only A on 1213–1275. Use an initial A hold from row
1213 of 0, 1, 2, 3, 4, 6 or 8 updates. Independently use no further A press,
or a one-, two-, three- or five-update hold beginning 1226–1244. Takeoff
attempts can fall on airborne frames. Every other controller bit, both ports
and all original movie data outside this range are inherited. The parent's
contact inputs are unchanged through 1292. There are 539 explicit entries,
including one exact parent repeat, per base movie, 1,617 total entries, and
three automatic direct/restored baseline comparisons. The total budget is
133,476 native updates. Retain full snapshots on 1276–1292 and the observed
support, contact, flag grab and engine-5 milestones.

Generate with `python3 experiments/E080-one-one-stair-descent/scout.py PARENT`
for each `PARENT` in `stock`, `phase`, `lead`. Use the unchanged V2 input harness:

```sh
python3 scripts/try_inputs_v2.py --config local/experiments/E080/generated/stair-PARENT.json \
  --movie MATCHING_PINNED_PARENT.fm2 --out local/experiments/E080/stair-PARENT-001
```

The initial horizon scores contact only. A changed competitive contact will
be evaluated in a fixed follow-up through 1-2 and independently replayed from
the original start if it improves actual section timing. Full trial dumps and
unselected movies remain in `local/experiments/E080/`.
