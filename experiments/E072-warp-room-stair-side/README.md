# E072 · Enter the World 8 warp chamber from the staircase

## Hypothesis and objective

The parent record is R000. Use the complete input movie
[E017 coast-nine-frame-retimed](../E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2)
to enter the isolated 4-2 ground warp room on 7238. This input sequence
ties R000's playable 8-1 at 7933. Its original-start native observation
activates the World 8, 7 and 6 pipes at X882.0625/Y32, camera 770, frame
7598. The roof route runs farther right, drops past the roof and returns
left to the World 8 pipe on 7714. The local pipe deadline for the
previous 8-1 boundary is 7710. Earlier actual playable 8-1 at 7912
would warrant replaying the entire movie in pinned FCEUX.

The alternate route would go directly through the left stair/roof
junction, activate the pipes from inside the chamber and reverse there.
This could avoid the long run over the roof and the drop at its right
edge. Read-only source and existing level observations show a real
obstruction. The last two staircase columns cover X752–783 starting
at Y80. The roof at X768–959 begins at Y64. The first pipe begins at
X800/Y160. The test targets shallow stair contact and then a side
contact under the left lip. Ordinary foot height alignment reaches
the top of the stair at Y48. For deeper samples, `DoFootCheck`
passes the current moving direction to `ImpedePlayerMove`, which
can shift Mario a pixel and stop horizontal movement. The direction,
head/side probe positions and vertical timing determine whether
Mario can continue through this junction. The untested hypothesis
is that a different jump height and direction change could put him
on the chamber side at Y64 or below.

Source uses `L_GroundArea16`, `StaircaseObject`, `DoFootCheck`,
`DoPlayerSideCheck`, `ImpedePlayerMove` and `ScrollLockObject_Warp`.
The archived E025 loaded column observations establish the stair,
roof and pipe positions. E017's original-start native trace
establishes the control-6 activation and the comparator.

## Reproduction and fixed input bounds

Branch after 7526 at X702.0625/Y96, grounded at raw speed 40,
facing left, camera 590, area pointer 47 and entrance 0. End at
7580. Use 24 approaches combining fresh A on 7527, 7528, 7530 or
7532 with holds of 1, 3, 5, 7, 10 or 14, plus one straight run and
the exact imported jump through its grounded top-stair contact at
7542. Right+B fills the rest of the window.

For each approach test the uninterrupted route and the following
input changes over the stair junction:

- Left+B for 2, 6 or 12 updates and Left+Right+B for 6 updates,
  beginning 7542, 7545, 7548, 7551 or 7554.
- A one-update Right+B+A pulse on 7549, 7552 or 7555.

This yields 624 changed-policy entries, one automatic baseline and
one replay check. Preflight counted 622 distinct movies including
the control. Budget 41,330 native updates and 12,500 event-context
snapshots. A passing result must have a live chamber-side position
at X784–838 and Y64–176. Observe the highest grounded stair and
both feet and side-contact behavior before interpreting misses.
A useful partial position may warrant another fixed contact test.
This pilot ends before World 8 pipe activation. Only the
game-controller masks change in the histories.

```sh
python3 experiments/E072-warp-room-stair-side/pilot.py
python3 scripts/try_inputs_v3.py --config local/experiments/E072/generated/stair-side.json \
  --movie experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2 \
  --out local/experiments/E072/stair-side-001
```

The [definition](definition.json) pins the starting movie, source,
archived observations, toolchain and generated input set. Trial
dumps and full unselected movies stay in ignored
`local/experiments/E072/`.

## Measured outcome

All 625 logical episodes and the restoration check completed.
There were 199 refreshed side-contact events and 55 landings at the
highest stair. No tested history reached the chamber-side milestone.

The best shallow side approach used A7527–7540, followed by Left+B
7542–7553. It reached X759.1875/Y47 at 7553 with raw speed 0 and a
refreshed side timer. It landed another pixel left on the next
update and remained on the highest stair. The deepest sampled
approach with Y at least 64 reached X741.875/Y64 on 7545. It used the
same launch with A held five updates and Left+B 7542–7547. It also
lost all horizontal speed and retreated. The automatic control
was on top of the roof at X837.0625/Y32, raw speed 40, at 7580.

The two useful states identify separate contact faces. At shallow
height the side probe meets the roof beginning at X768. At deeper
height it meets the staircase beginning at X752. The tested input
changes did not produce movement through either face, or a useful
pipe-chamber position. The existing 7598 activation still provides
a target for other physical routes. No new World 8 pipe entry or
8-1 split was reached. The reported contacts are native evidence.

Reproduce the contact counts, sampled positions and baseline with
[the catalog](catalog.py). The [compact evidence](evidence.json)
records the selected frames. The full input exports stay in the
ignored trial output because none passed the route gate.
