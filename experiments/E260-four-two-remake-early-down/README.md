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
