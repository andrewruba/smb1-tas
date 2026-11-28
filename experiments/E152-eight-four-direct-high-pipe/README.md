# E152 · Jump directly between the high and plant pipes in 8-4

R000 enters the raised pipe on 16184, starts the fish room
on 16354 and finishes with 17,868 displayed frames. A new
route needs a correct latch by 16183 and a verified full
finish and ending.

At 15971 the verified E088 movie is on the first high pipe
at X1941.0625/Y128, moving right at raw 40. E088's follow-up
changes takeoffs on 15972–15978 and lands on the lower floor
before the later plant pipe. E089's earliest approach from
that lower floor lands beyond the plant at X2133.5625/Y144
on 16048. A direct jump from the high pipe's eastern end can
reach the same plant pipe from above. The 15987 running jump
after X1978.5625, holding A for 32 updates, projects a
Y144 support at X2131.0625 on 16047. The plant's actual
hitbox and the landing order must be observed.

Use the original-start E088 `early-next-pipe-takeoff.fm2`
through 15971. Use Right+B except for one preparation on
the update before takeoff, selecting Right+B, Left+B,
Left+Right+B or B alone. Launch with Right+B+A on
15981–15988 and hold A for 26–34 updates. Use Right+B
through 16058. The 288 changed inputs and one control
preserve original commands and controller 2. Record accepted
takeoff, the live plant, and the first real pipe support.

A distinct supported pose can earn a fresh jump toward the
decorative pipe. Only an earlier actual raised-pipe transition
can establish a speedup. Keep exhaustive trial data under
ignored `local/experiments/E152/`.

```sh
python3 experiments/E152-eight-four-direct-high-pipe/transfer.py
```
