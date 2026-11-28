# E243 · Steer into the 4-2 roof corner during an earlier descent

E122 enters the World 8 pipe on 7711 and ties R000's playable
8-1 on 7933 and displayed finish on 17,868. A correct pipe entry
by 7710 can test the earlier playable boundary on 7912. The actual
split and original-start displayed axe decide whether time is saved.

## Starting state and finite input test

E145, E162 and E229 start their roof falls from ordinary Y32
run-offs. E197 starts the jump before the scroll lock and discards
any state where the foot or side samples the roof again. Its
[verified jump](../E197-four-two-preactivation-roof-hop/candidates/prelock-pipe-support.fm2)
passes Y57 on 7638, three updates before E122 clears the roof,
but still moves right. The measured right-pipe support on 7656
is 13.3125 pixels short under the relaxed return.

The verified foot check can apply a one-pixel west correction at
Y37–47 when Mario moves right. The first side check can then push
him back east if his horizontal speed points west at Y48–55.
Steering during the actual corner sample can change the order of
these responses. Test whether the earlier descent can retain
enough westward position and speed to help the return.

Preserve the verified E197 movie through 7606, including its fresh
running jump on 7590 and warp selection on 7596. Hold A for a
total of 17–21 updates from 7590. Switch from Right+B to Left+B
on 7615, 7616 or 7617. Independently choose any of the four
horizontal masks with B on the first three updates of the clean
vertical arc predicted to be at Y37 or lower on screen. Continue
Left+B through 7662. The vertical calculation places these
three-update windows on 7633–7635, 7635–7637, 7636–7638,
7637–7639 and 7637–7639 respectively. It sets the trial window.
Actual foot and side collisions are measured in the emulator.
Keep simultaneous directions, player 2 and the movie commands.

Run 960 schedules in three batches, with a direct and restored
control per batch and at most 76,914 emulated advances.
Observe corner contacts, renewed roof support, first leftward
clearance in Y56–63 and the first right-pipe support. Rank the
supports using E131's two-raw-unit relaxed acceleration and
X812.9375 on 7710. Replay the best changed support and any
distinct leading contact in pinned FCEUX from power-on. An
eligible projection earns an actual return and Down comparison.
Unselected movies and full traces stay under
`local/experiments/E243/`.

```sh
python3 -B experiments/E243-four-two-airborne-roof-corner/compare.py check
python3 -B experiments/E243-four-two-airborne-roof-corner/compare.py run
python3 -B experiments/E243-four-two-airborne-roof-corner/compare.py report
```

## Verified result

All 960 changed schedules and three restored controls completed. Of the
changed paths, 512 land back on the roof, 88 record a changed collision
mask at the corner and 400 obtain right-pipe support by 7662. No support
passes the relaxed World 8 mouth check.

The [best return](candidates/roof-reland.fm2) lands back on the roof on
7632, walks off again and matches E122's first westward clearance position
and speed three frames later. It reaches the right pipe on 7662 at
X937.75/Y128 and raw speed −24. Its relaxed deadline position is X821.25.
That improves E197's best projection by five pixels and remains 8.3125
pixels east of the mouth. E122's ordinary run-off still starts its pipe
return three frames earlier from the same position and speed.

The [best corner-contact return](candidates/corner-contact.fm2) reaches
X957.5/Y40 with the left side bit clear on 7637. It reaches the right
pipe on 7659 at X947.6875/raw −16. The relaxed deadline position is
X828.4375, 15.5 pixels short. Pinned FCEUX verifies both selected
original-start movies and matches all nine checked native RAM snapshots.
The first cold attempt for the corner-contact movie timed out before
producing a trace. The offscreen retry completed from power-on.

[Compact evidence](evidence.json)

```sh
python3 -B experiments/E243-four-two-airborne-roof-corner/compare.py report \
  | diff -u experiments/E243-four-two-airborne-roof-corner/evidence.json -
```
