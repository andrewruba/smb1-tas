# E357 · Bound a second 4-2 roof jump after the warp lock

E122 and E311 reach the World 8 pipe on 7711 and playable 8-1 on
7933. A comparable latch by 7710 can target playable 8-1 on 7912.
Only an original-start playable split and calibrated displayed axe
replay can establish a run gain.

E354 tests one new running jump, a normal reland, and an ordinary
run-off. E355 tests one fresh jump with no intervening reland. A
second fresh jump after a regular roof reland could give another
turn without requiring a ground run-off. Test whether its extra
vertical travel still permits the return.

## Bounded comparison

Use the pinned E122 state on 7596, X882.0625/Y32 at raw speed 40,
camera X770, warp control 6. Confirm the E350 live controls and
the identical starting position and raw speed in all 64 measured
E132 phases. Review the verified dry jumping, landing and horizontal
movement branches and the E025 loaded east shaft. Compare every
ordinary continuous A-hold profile used by E350, including longer
holds until release can no longer change the rising force. Derive
the earliest normal reland and second launch, and latest possible
second launch even at cap speed after its first downward roof gate.

Check the one possible exception to simply sharing E350's relaxed
prelaunch movement. A first hop could travel beyond the roof edge,
then turn west and reland before the later launch. Use a reverse
short-horizon raw-speed recurrence before the first possible west
movement. Give it up to two raw units of acceleration each update,
cap changes and even the grounded skid option in air. Also grant
running cap on every earlier update. Use the loaded tiles to check
whether a wall or earlier side correction could change that bound.
If first-hop movement always stays west of the lip until reland,
verify that E350's relaxed ground relation contains ordinary
air motion there, and compare the checked direct-jump cohort
dates against the earliest second launch. Verify the retained
E350 relaxed receipt and require at most one million additional
arithmetic moves. This model uses ordinary dry jumps and stock
movement. A first launch before the lock needs a separate check.

If the screen leaves an admissible two-hop gate, retain its date and
state for a separate exact comparison from the original-start movie.
An actual candidate needs correct destination, playable 8-1 and
calibrated pinned finish evidence. No new gameplay trial is planned
unless the arithmetic yields a qualifying gate.

## Result

The three ordinary dry jump classes take at least 21, 24 and 21
updates, respectively, from launch to the first downward roof-height
sample. A first jump begun after 7596 can first reland on 7617.
The second jump can therefore first launch on **7618**. Even allowing
full running speed all the way west from X957, its first downward
sample must occur by 7652. Its latest possible launch is 7632, so an
eligible first hop must reland by 7631.

A path that crosses X957 before its first reland has to move back
west to reach the Y32 roof. The east wall cannot help its turn. Even
uninterrupted cap travel reaches only X969.5625 by 7631, short of the
first possible wall contact at X979. Between the lip and the wall,
the Y32–36 landing band has air at both side probes, so it supplies
no westward collision correction for a normal reland.

In the relaxed movement relation, the seven raw speed maxima before
a westward update, in reverse order, are 10, 12, 14, 16, 18, 20 and
22. This grants the ground skid and walking cap drop even in the air.
With at most 34 updates before that westward step, grant raw 40 on
the other 27. The upper position is then
`882.0625 + (27 × 40 + 112) / 16 = 956.5625`, west of X957.
There is no time to cross the lip and return before the latest reland.

While the first hop stays west of the lip, E350's relaxed prelaunch
movement includes all ordinary air speeds in addition to ground
movement. The reland has no horizontal correction there, and a fresh
jump initializes its vertical fractions. The checked 100 relaxed
launch and fall combinations permit their latest launch on **7616**,
two updates before the earliest second launch. This covers post-lock
first jumps from the measured lock position and speed. A jump begun
before the lock is outside this timing bound. No new input movie
qualifies for replay.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E357-four-two-postlock-two-jump/two_jumps.py \
  | diff -u experiments/E357-four-two-postlock-two-jump/evidence.json -
```
