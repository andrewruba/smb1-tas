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

## Wait for the plant to retract

The first screen completed all 64 changed histories with the restored
comparison. None latched the low pipe. Fifty-six were already injured
by 15559. A three-update A hold from 15538 lands at X812.5625/Y144 on
15552 and hits the X824 plant on the next update at X815/Y144. A
separate survivor, `j15536-h1-neutral`, stops at X802.0625/Y176 and
zero speed on 15563. Use its exact early inputs as the waiting seed.

The source gives the plant bottom Y176 and upper limit Y152. It moves
one vertical pixel every other game update when active. The retained
seed sees its first descending pixel on 15566. At that pace the plant
reaches Y176 on 15612. Once down, `ChkPlayerNearPipe` prevents it from
rising within 32 integer X pixels. Allow two more updates at the
observed branch position. Measure the actual buried pose on replay.

Use the saved short-jump input through 15563, then neutral through
15613. From 15614 hold Right+B and start A after 0, 4, 8, 12, 16, 20,
or 24 updates. Hold A for 8, 12, 16, 20 or 24 updates. At each of
three phases, replace the direction with effective Down on every third
update from 15635, 15636 or 15637 through 15692, preserving the chosen
A hold. Restore the inherited suffix on 15696. The 105 changed
histories and both baseline comparisons run through 15922 with at most
58,000 native advances. Independently replay the actual low pipe that
scrolls farthest, or the earliest correct room-two arrival if one occurs.

```sh
python3 -B experiments/E238-eight-four-low-pipe-return/low_pipe.py check --wait
python3 -B experiments/E238-eight-four-low-pipe-return/low_pipe.py play --wait
```

## Verified result

After both comparisons, 169 changed histories completed. In the
waiting batch, 76 latched the low pipe within the traced input window.
The earliest was 15640. Every traced latch kept destination 101/1
during the whole descent and returned to playable room one 170 updates
later. Five other histories reached room-one control on 15917 with
their pipe latch outside the captured window. Only the two unchanged
controls reached playable room two in the waiting batch.

The [farthest-scrolling witness](candidates/low-pipe-return.fm2) sees
the plant fully buried on 15612. It enters on 15646 at X828.3125/Y144
with camera X716. The camera continues to X749 before loading room
one on 15816 at X312/Y144. That peak is 276 pixels below the correct
room-two selector. Pinned FCEUX from power-on matches all 2,048 RAM
bytes on 134 trace frames and at the playable reload. The immediate
batch's only changed movie to reach room two passes over the low pipe
and ties 15917. No earlier correct room or finish qualifies.

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E238-eight-four-low-pipe-return/candidates/low-pipe-return.fm2 \
  --out local/experiments/E238/fceux-low-pipe-001 --start 15551 --end 15922
python3 -B experiments/E238-eight-four-low-pipe-return/catalog.py \
  | diff -u experiments/E238-eight-four-low-pipe-return/evidence.json -
```
