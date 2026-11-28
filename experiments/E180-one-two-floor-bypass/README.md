# E180 · Run under the middle shelves in 1-2

## Starting state and hypothesis

Benchmark R000 reaches playable 4-1 on frame 3981 and finishes on 17,868
displayed frames. [E177's low running arc](../E177-one-two-midcourse-jump/candidates/low-running-arc.fm2)
passes beneath the Goomba that defeats the faster high jump, crosses the
floor gap, and reaches X1352.6875/Y176 at raw running speed40 on 3040.
Pinned FCEUX measures a 2.25-pixel X lead there. The next neutral stretch
brakes Mario on the floor, reducing raw speed to 37 by 3044 and 25 by 3060.

The byte-identical game's `OnGroundStateSub` calls `ImposeFriction` even
without a direction. `JumpSwimSub` skips friction on neutral airborne
updates. The unchanged shelf route was still airborne during the input
sequence that lost speed on the lower route. Keep Right+B across the flat
floor under the shelves, then use a high running jump over the next Goomba
group to rejoin the first pipe. This changes the route after the original
Goomba encounter. Existing E177 snapshots show solid floor tiles below the
shelf through at least X1616 and active approaching Goombas near X1574, X1597
and X1621 on the R000 replay at 3100.

## Bounds and score

Replay the exact pinned E177 low movie through 3040 in ordinary controller
playback. Run Right+B up to each takeoff on 3108–3116, then hold A for 20,
24, 28, 30, or 34 updates. Compare continuous Right+B to releasing the
direction at takeoff and resuming original steering after 3155. From 3156
through 3310, inherit the stock A pattern with offsets of −1, 0 or +1.
Also compare two fixed running controls through 3310, with no A and with
unchanged stock A. There are 272 distinct changed movies from that prefix,
one unchanged parent and a separate restoration check. The native budget
through 3325 is 81,130 frame updates.

Score the actual grounded floor at X1530 or farther on or before 3112,
running support on the first pipe (R000 X1640.4375/Y128 at frame 3156),
and the next flat section at X2030 or farther (R000 frame 3312). Track
Mario's movement, support, camera and enemy state. Treat a changed arrival
as useful only if it survives the Goomba group and the later pipe line.
A meaningful continuing lead earns a separately bounded test with the warp
approach, correct World 4 pipe and playable 4-1 scored against R000. The
conditional earlier entry is 3758, compared with R000's 3766. Pinned
FCEUX from the original start verifies selected outcomes. Generated files
and bulk observations stay in ignored `local/experiments/E180/`.

```sh
python3 experiments/E180-one-two-floor-bypass/floor.py
python3 scripts/try_inputs_v2.py \
  --movie experiments/E177-one-two-midcourse-jump/candidates/low-running-arc.fm2 \
  --config local/experiments/E180/floor.json \
  --out local/experiments/E180/floor-001
```

## Floor screen

All 272 changed movies completed the native horizon. On frame 3111, 152
reach X1530 in grounded running state, one update before R000. Of the 91
that make the first pipe support, 24 do so on 3154, two updates before
R000. Eleven reach grounded running X2030 on 3311, one update ahead.
The best 3325 position is X2065.1875, 2.25 pixels ahead of R000, in both
a grounded state with camera X1953 and an airborne state with camera X1855.
Pinned FCEUX confirms the three earlier landmarks in the
[grounded route](candidates/floor-bypass.fm2), including X1637.6875/Y128
at raw speed40 on 3154.

## Follow-up: carry the floor lead through the warp approach

Use three measured original-start movies through frame 3325. The grounded
route launches above the new Goomba group on 3113, first supports on the
pipe on 3154, and reaches grounded X2030 on 3311. The two airborne seeds
reach the same X with less camera progress and different acceleration force.
The saved state may change the timing of the later jumps and the wall clip.

| Seed | Native movie | Y | Camera X | Force |
| --- | --- | ---: | ---: | ---: |
| `ground` | `j3113-a28-shift-1-run` | 176 | 1953 | 48 |
| `air` | `floor-stock-a` | 157 | 1855 | 48 |
| `coast` | `j3112-a34-shiftp0-coast` | 157 | 1855 | 108 |

Independently shift the final staircase/lift A pattern on 3326–3545 and
the complete wall controller pattern on 3546–3645 by −2 to +2 updates.
Preserve other inputs until the original pipe-entry request. Test a
dedicated Down on 3758 or 3766, replacing the original single Down when
using 3758. This is 49 genuinely changed movies per seed plus the
unchanged continuation through 4010 and its restoration check. Each run
allows up to 38,260 frame updates, for 114,780 across the three seeds.
Observe wall crossing, warp mapping, grounded return at the pipe,
correct World 4 pipe entry and first playable 4-1. R000 enters on 3766
and reaches playable 4-1 on 3981. Confirm any earlier or equal split and
the selected earlier lower-route landmarks in pinned FCEUX.

```sh
python3 experiments/E180-one-two-floor-bypass/carry.py
```

For each entry in the seed table, run the existing V2 harness with
`--movie local/experiments/E180/floor-001/candidates/<native-movie>.fm2`,
`--config local/experiments/E180/carry.json`, and a new `--out` path such
as `local/experiments/E180/carry-ground-001`.

### Carry result

The three batches completed all 147 changed histories. The grounded seed
with the A pattern shifted two updates earlier gives pipe support on
3546 at X2617.6875, Y128 and speed40. This is two updates earlier than
R000 first grounds at Y128, at an X lead of 2.25 pixels on 3546. Mario's
camera is at X2498 against R000's X2501 on that update. Ten variants with
this same grounded seed and A pattern survive to the wall. Sliding the
whole inherited wall pattern still puts them west of the narrow footing
where R000 jumps through. None crosses X2688 or activates the warp.
Pinned FCEUX reproduces the [earlier exit support](candidates/early-exit-support.fm2)
and subsequent ejection during the inherited wall sequence.

## Follow-up: separate the two wall-approach jumps

Resume the exact grounded seed with the advance in lift-jump timing
through its Y128 pipe support on 3546. The stock sequence couples the
first hop off that pipe, the running rise from the next ledge and the
collision setup. Changing a whole sequence in the preceding screen could
only move those timings together. This screen changes the short first hop
and the running second hop independently. `CheckForJumping` requires a
fresh A on support. `X_Physics` and the background collision check then
determine the speed and height at the narrow footing.

Use a one-update first A on 3548–3551. Compare three approaches through
input 3568: continuous Right+B, neutral through 3554 followed by Right
through 3566, and that same neutral approach with one Left on the update
before the first A to prepare facing. The next A begins at 3557–3563
with a hold of 4, 5 or 6 updates. Beyond 3566 the quiet approach inherits
stock steering and may finish the second A hold. Inherit the rest of the
wall and return inputs, with dedicated Down at either 3758 or 3766.
This tests 504 changed controller histories through 4010, the unchanged
parent and its restoration check, at most 238,330 frame updates.

Treat wall crossing and Warp Zone activation as diagnostic. Score the
correct World 4 pipe and first playable 4-1. If a candidate reaches both,
use its exported movie as the parent of a separate no-op run through 4010,
with the independent direct and restored comparisons both required to
reproduce the correct pipe and playable arrival. Verify a measured timing
candidate from the original start in pinned FCEUX.

```sh
python3 experiments/E180-one-two-floor-bypass/wall.py
python3 scripts/try_inputs_v2.py \
  --movie local/experiments/E180/carry-ground-001/candidates/lift-2-wall0-down3766.fm2 \
  --config local/experiments/E180/wall.json \
  --out local/experiments/E180/wall-001
```

A qualifying replay uses its exported movie with `wall-restore.json`
instead of `wall.json` and a fresh output directory.

## Contact repair result and verification

Sixteen of the 504 changed histories ground at Y64 on 3578. The retained
[wall-footing route](candidates/wall-footing.fm2) reaches X2675.1875 on that
update, 6.125 pixels west of R000's X2681.3125. No variant crosses X2688,
activates warp control 4, or reaches the correct pipe or playable split by
4010. The candidate restoration run had no qualifying movie.

The five native batches cover 923 distinct changed histories and 434,240
frame updates including controls. Three original-start replays in pinned
FCEUX 2.8.0 match all 127 compared 2 KiB RAM snapshots. The wall-footing
replay continues through 4010 and reproduces the failed carry. The
[evidence bundle](evidence.json) provides the input, emulator and trace
hashes, run counts, and measured checkpoints. Reproduce each replay using
`experiments/E105-eight-four-nearer-fish/verify.py` with the movie and frame
window below. Set `QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy` and use
a fresh `--out` directory under `local/experiments/E180/`.

| Movie under `candidates/` | `--start` | `--end` |
| --- | ---: | ---: |
| `floor-bypass.fm2` | 3108 | 3325 |
| `early-exit-support.fm2` | 3545 | 3595 |
| `wall-footing.fm2` | 3546 | 4010 |

The lower route carries 2.25 pixels into the exit approach and reaches
its support two frames early. The tested wall contacts lose that lead.
