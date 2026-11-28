# E238 · Take the earlier low pipe in the first 8-4 room

R000 takes the first pipe into room two on 15747, then reaches playable
room two on 15917. An earlier arrival could help the raised-pipe
footing that E129 bounds from the fixed arrival. E125 already tested
the ordinary opening staircase to the earlier-pipe position gate.

An earlier live vertical pipe begins at X816/Y176. The loaded
block-buffer tiles are `$10,$11`, so the small Mario foot probes
X+3 and X+12 can latch it at integer X820–828. R000 passes these
positions above the pipe and lands on its outer edge at X842.5625.
Try shortening or advancing the running jump, then press Down while
Mario's feet can meet both mouth tiles. The real score is playable
castle room two before 15917, then the calibrated displayed axe.

## Destination and descent bounds

`E_CastleArea6` has a page-1 destination at X896 and the required
area `$e5`, entrance 7 destination at X1328. The page controls on
the preceding platform object and the second destination advance the
enemy data page to five. `CheckRightBounds` allows its record only when
the camera right edge plus 48 pixels reaches that column. The camera
right edge is left plus 255. The earliest camera left is therefore
X1025. R000's verified trace first selects the two destinations at
camera X593 and X1025, respectively. `ScrollHandler` prevents an
ordinary return to the low pipe after the later selection. The maze
loopback changes position and block-buffer pages later in the route.
It is outside the low-pipe comparison.

During `VerticalPipeEntry` the game can keep applying saved positive
scroll, and enemy data can still update before the area reload. The
maximum rightward dry running step supplies three integer scroll pixels.
Grant all 48 descent updates three camera pixels and start the camera
at the farthest eligible low-pipe X828. This reaches camera X972,
53 pixels short. The X1120 horizontal platform is the only carrier in
the preceding enemy records. E027's westward platform range comes no
closer than about X1068, beyond the fixed pipe position and any left-edge
camera clamp during the descent.
Verify how much scroll an actual low-pipe descent keeps and where it
arrives. These claims concern the stock tile, enemy records and ordinary
camera movement in the original NTSC game.

## Fixed controller comparison

Replay R000 from power-on through 15535. From 15536 hold Right+B until
a jump on one of 15536–15543. Test either A alone or Right+B+A for
one, three, five, or seven updates. Coast with no direction after
the A hold. On 15554–15558 hold Down alone, then continue neutral
through 15563 and restore the original inputs on 15564.

Use the bounded V2 harness with 64 changed histories, one explicit
unchanged repeat, a direct baseline, and the restored comparison.
The end is 15922 and the emulation budget is 42,000 advances.
Preserve both movie command and controller 2 rows. Measure actual
low pipe latch, camera during the entire pipe descent, and the actual
room code and first playable state. Replay the earliest correct
arrival or the highest-scrolling low-pipe witness in pinned FCEUX.
A correct early arrival earns a continuation to the calibrated axe.
Keep unselected movies and traces under `local/experiments/E238/`.

```sh
python3 -B experiments/E238-eight-four-low-pipe-return/low_pipe.py check
python3 -B experiments/E238-eight-four-low-pipe-return/low_pipe.py play
```
