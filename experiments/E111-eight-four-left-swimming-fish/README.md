# E111 — Spawn a left-swimming Cheep Cheep in 8-4

R000 enters the water pipe on 16549 and starts playable water
on 16719. The earlier target is actual pipe entry by 16548
and playable water by 16718. A timing candidate must then
finish from power-on in pinned FCEUX before 17,868 displayed
frames and complete the ending.

E073 and E105 repositioned right-swimming Cheep Cheeps by
changing Mario's speed during their births. In the verified
PRG0 `InitFlyingCheepCheep`, zero horizontal speed takes a
separate branch. When bit 1 of the selected position-table
index is set, the fish spawns east of Mario and its horizontal
speed becomes negative. The timer and object slot still have
to allow the birth. An incoming fish could meet Mario sooner
and higher than the existing right-swimming setups. Observe
the actual birth and position before treating it as a usable
contact.

The archived R000 fish appears in slot 0 on 16437 and the next
fish in slot 3 on 16453. The strongest late parent in E105
spawns its first fish on 16440 and slot 3 on 16472. Read-only
RNG observations on those two later birth dates predict these
stationary-player alternatives:

| Birth | Slot | Position index | Spawn offset | Fish raw X speed |
| --- | ---: | ---: | ---: | ---: |
| 16453 | 3 | 15 | +104 | −14 |
| 16472 | 3 | 14 | +144 | −14 |

The launch is only relevant to a timing attempt if Mario can
recover to the actual camera load and return to the pipe.
The destination needs camera X3345, and the mouth requires
X3396–3404 and Y80. Those constraints are scored independently
of the fish birth.

## Fixed birth scout

Use original-start R000 through 16425 at X3263.25/Y96,
right speed 40. For the later screen use the exact
`left-16422-h7-p4` export from E105's `scout-001` through
16441 at X3296.375/Y96, right speed 40 and frenzy timer 31.
Its full input hash is checked before running.

Run Right+B through the chosen brake start. On that update
use Left+B or Left+Right+B. Then use Left+B until the first
B-only update. Grounded B alone can clear low speed using
`GetPlayerAnimSpeed`, without issuing another directional
acceleration. Hold B alone until the chosen family's fixed
recovery update and use Right+B through 16530.

- Early family: brake starts on 16429–16440, B alone starts
  on 16448–16456, Right+B resumes on 16457. 216 changed histories.
- Late family: brake starts on 16442–16461, B alone starts
  on 16464–16473, Right+B resumes on 16474. 400 changed histories.

Use the unmodified NES game, recorded Controller 1 masks
and read-only game observations. Preserve Controller 2 and
the original commands. Both families get direct and restored
parent controls. The combined ceiling is 91,534 updates.
Record actual left-swimming births, X separation, Y, recovery
speed and camera. Independently replay decisive new births
from power-on in pinned FCEUX. Define contact and return
inputs separately if a measured birth can plausibly help
the transition.

```sh
python3 experiments/E111-eight-four-left-swimming-fish/scout.py --check
python3 experiments/E111-eight-four-left-swimming-fish/scout.py early
python3 experiments/E111-eight-four-left-swimming-fish/scout.py late
```

Bulk outputs are ignored under `local/experiments/E111/`.

## Contact screen from actual stationary births

The scout finds 68 early and 288 late slot-3 births with
leftward raw speed −14. Select the furthest-right zero-speed
poses on 16453, 16454 and 16472. They place the fish at X3415,
3424 and 3498, respectively. Try recovering from the very next
update, including the first two to four updates still spent
stopped in the early scout. In the selected 16454 scout the
fish and Mario reach X3379.375 and X3378.5625 on 16505.
The fish is at Y62 and Mario is still at Y128. A jump can
change that vertical separation. The late fish is at X3460.375
and Y82 on 16515.

For each exact original-start seed replay through its birth.
Resume Right+B immediately or use Left+Right on the first
recovery update and a one-update Right+B+A hop on the next.
Add a separate jump on 16486–16500 for the early group or
16494–16510 for the late group, with A held 4, 8, 12 or 18
updates. Continue Right+B, or change to Left+B on 16508,
16514 or 16520. Preserve both scheduled A holds and use the
unmodified game and Controller 1 only.

The three batches contain 1,504 changed histories and are
bounded at 184,993 native advances through 16550. Look for an
actual stomp on slot 3 and destination 2/0. Check the 16548
deadline pose of any path accomplishing both. A live leftward
approach within reach of the mouth earns a separate pipe,
water-entry and full-run test.

```sh
python3 experiments/E111-eight-four-left-swimming-fish/contact.py --check
for seed in early next late; do
  python3 experiments/E111-eight-four-left-swimming-fish/contact.py "$seed"
done
```

## Verified result

The 616 scout histories produce 356 leftward births in slot 3.
Pinned FCEUX confirms the [early fish](candidates/early-left-fish.fm2)
born at X3424 on 16454 and the [late fish](candidates/late-left-fish.fm2)
born at X3498 on 16472. The replays start from power-on and
agree with all 2,048 RAM bytes on each of 124 shared observations.
Both fish move left at raw speed −14.

The 1,504 follow-up histories record no stomp on the selected
fish. Sixty select the water destination. The earliest does so
on 16528 at X3458.625, with raw speed 40 to the right. Granting
immediate full leftward speed still puts Mario at X3408.625
on 16548, 3.6875 pixels outside the mouth. No history earns a
pipe-entry timing continuation.

Separately apply E105's horizontal relaxation to the three
observed birth positions. It freely grants the grounded
speed reductions, early skids, every forward integer camera
step and a valid landing. The recurrence uses exact X
sixteenths, raw speed and maximum camera. It runs 293,177,367
transitions and keeps the following best loaded deadline
positions. An ordinary stomp changes vertical velocity. The
bound covers frames with ordinary horizontal movement and
leaves extra horizontal position writers outside its scope.

| Birth | Start X | First possible camera 3345 | Best loaded X on 16548 | Short of mouth |
| --- | ---: | ---: | ---: | ---: |
| 16453 | 3311.75 | 16521 | 3425 | 20.0625 px |
| 16454 | 3312.75 | 16522 | 3425.75 | 20.8125 px |
| 16472 | 3354.5 | 16523 | 3429 | 24.0625 px |

[Native and FCEUX evidence](evidence.json) · [Horizontal results](horizontal.json)

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E111-eight-four-left-swimming-fish/candidates/early-left-fish.fm2 \
  --out local/experiments/E111/fceux-early-birth-001 --start 16436 --end 16530
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E111-eight-four-left-swimming-fish/candidates/late-left-fish.fm2 \
  --out local/experiments/E111/fceux-late-birth-001 --start 16442 --end 16530
python3 experiments/E111-eight-four-left-swimming-fish/catalog.py
for seed in early next late; do
  python3 experiments/E111-eight-four-left-swimming-fish/horizontal.py "$seed"
done
```
