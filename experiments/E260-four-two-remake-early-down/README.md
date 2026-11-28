# E260 — Move Down one frame earlier in two archived 4-2 source entries

The E122 and E236 remake movies latch the correct 4-2 source pipe on
7161. The remake enters the World 8 pipe on 7711 and starts playable 8-1
on 7933. On the measured loading path a correct source entry on 7160
could enable a World 8 entry on 7710 and playable split on 7912. Score the
intended playable room and actual later split before counting saved time.

## Starting state and hypothesis

Use the two archived [E236](../E236-dj-public-warps-comparison/README.md)
movies `remake.fm2` and `first.fm2` with the documented neutral second
port. Their archived observations agree on X1347.0625/Y128 and camera
1215 on 7159 and X1348.0625/Y128 and camera 1216 on the neutral update
7160. Down on 7161 selects destination 47/0. Entering on the prior
update may reuse its saved scrolling during the vertical pipe descent.
The camera threshold 1217 admits the next row-$0E record for destination
66/8. The [E054 audit](../E054-route-prerequisite-audit/normal-four-two-slots/README.md)
identifies full occupancy of all six enemy slots as one way to stop the
enemy data routine dispatching that record. Five ordinary slots leave
the sixth eligible. The available E236 timing traces lack those flags.

## Fixed observation and trial

Pin both E236 movies and their complete timing receipts. For each, replay
the unchanged movie and one fixed alternative from power-on in pinned
FCEUX, recording full internal RAM from 7150 through 7245. The sole
alternative moves the Down pulse from 7161 to 7160. All other controller
bits, movie commands and rows stay identical. Four serial original-start
replays advance at most 28,980 frames. The stock input observer retains
both controller directions without writing to game memory.

Compare first pipe engine update, position, camera, saved scroll, six
enemy-slot flags, enemy parser state, destination and first room control.
If either earlier latch preserves 47/0 and enters the intended room,
carry its exact movie into the measured World 8 continuation and verify
the actual split. An earlier playable 8-1 needs the calibrated full-run
replay before promotion. Keep generated movies and bulk traces in
`local/experiments/E260/`.

## Verified result

All four original-start replays complete through 7245. Each pair matches
all 2,048 RAM bytes on the ten sampled updates before the edited input.
Both unchanged movies latch on 7161 with zero saved scroll, preserve
47/0 throughout the descent, and reach the intended playable room on
7236.

In both edited movies, Down latches on 7160 at X1348.0625/Y128 and
camera 1216. Destination 47/0 is still present at the latch, with one
pixel of saved scroll. The descent moves the camera to 1217 on 7161.
On 7162 the camera reaches 1218, the enemy data offset advances from 15
to 18, and the destination changes to 66/8. Ordinary slot 0 and slot 5
are free at the rewrite. Neither edited descent has all six slots occupied
in any recorded sample.

Both edits load the underground entrance at X2072/Y32 on 7234. The
intended warp room is absent through the 7245 horizon. These two earlier
latches produce the same wrong destination. A future approach needs a
way to stop the saved scroll or preserve 47/0 through the descent.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E260-four-two-remake-early-down/compare.py check
for name in remake first; do
  python3 -B experiments/E260-four-two-remake-early-down/compare.py play --movie "$name" --control
  python3 -B experiments/E260-four-two-remake-early-down/compare.py play --movie "$name"
done
python3 -B experiments/E260-four-two-remake-early-down/compare.py report \
  | diff -u experiments/E260-four-two-remake-early-down/evidence.json -
```
