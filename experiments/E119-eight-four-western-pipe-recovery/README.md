# E119 · Recover rightward speed from the western 8-4 pipe footholds

R000 enters the raised pipe on 16184, begins the fish room on
16354 and finishes on 17,868 displayed frames. E017's Down
input on 16183 ends at X2435.9375/Y64. The mouth starts at
X2436. Target an earlier actual fish-room start and verify any
new finish from power-on in pinned FCEUX.

## Why change the first four steering inputs

The closest E017 route is at X2418.9375/Y73 on 16168, with
raw speed 6 and force 0. Farther east, the right-side probe
at X+13/Y+24 hits the pipe before the jump reaches Y71. A
slightly more western start may leave room for a different
acceleration remainder or one earlier applied Right input.
The E112 west-edge family always starts Left+A. That avoids
the immediate side correction but starts the recovery moving
left. It did not try neutral or Right on takeoff from the
same western states. `ImpedePlayerMove` leaves the cached
speed available to `CheckForJumping`, and `JumpSwimSub` masks
the horizontal input against the previous side collision.
Whether this preserves movement direction or reopens Right
sooner depends on the exact pose.

E018's fixed five-update high-cache jump lands on 16182 and
is grounded before Down. Its six-update jump remains at Y62
on 16183. A second A press while still airborne does not
restore launch gravity once `DumpFall` has written falling
gravity. Include both holds to detect a changed side contact,
and score effective Down on the actual landing update.

## Fixed controller test

Use six measured original-start histories through 16163.
The [seed definitions](seeds.json) pin the saved observations
and movies. All starts are grounded at Y96 with raw speed
zero, facing left, moving direction right and side mask 254.
The three reused E112 footholds are X2419 with forces 48, 72
and 160. The other histories are X2419.0625 with forces 248
and 252, and X2419.125 with force 104, the nearest new X class.

Use fresh A on 16164. Choose neutral, Right or Left+Right for
the first update on the reused footholds. Include Left for
the three new footholds. Independently choose neutral, Right,
Left or Left+Right on 16165 and 16166, then neutral or Right
on 16167. Hold A for 1, 2, 3, 5 or 6 updates. Use Right on
16168–16174, keeping A when held. Use the E017 near-miss tail
through 16182. Apply Down on 16183 for every hold, and also
test Right+B+Down on 16183 for holds five and six. Use Down
alone on 16184 and 16185. Inherit the remaining movie rows,
controller 2 and original commands.

Each reused foothold has 672 configured histories. Each new
foothold has 896. One west72 history and one lip252 history
duplicate their parents. There is one direct and one restored
parent control per batch, with at most 205,446 emulated updates in
total. Observe the 16168 side clearance and force, first
Y64 support, effective Down and position on 16183, and the
actual engine-3 pipe latch through 16186. If a new grounded
pose is competitive, use the pinned grounded model to check
its remaining ordinary movement. A new early latch earns a
separately measured continuation to the fish room and axe.

```sh
for seed in west48 west72 west160 lip248 lip252 inner104; do
  python3 experiments/E119-eight-four-western-pipe-recovery/scout.py "$seed" --check
  python3 experiments/E119-eight-four-western-pipe-recovery/scout.py "$seed"
done
```

Exhaustive observations stay under `local/experiments/E119/`.

## Verified result

All six batches completed 4,704 configured histories, including
two that duplicate their respective parents, and six restore
comparisons. There were 232 configured latches on 16184 and 338
on 16185. No changed latch occurs on 16183 or earlier.

The [fast early landing](candidates/fast-early-support.fm2) uses
A alone on 16164, neutral on 16165, then Right through 16174.
On 16169 it is at X2418.9375/Y72 with raw speed 6 and force
216, just west of the obstructing side probe. It clears that
row on 16170 and lands on 16173 at X2421.5625/Y64 with raw
speed 13. This is one pixel farther east and four raw speed
units faster than the best E112 landing on the same frame.
Its inherited tail has effective Down at X2433.5 on 16183,
enters the pipe on 16185 and reaches fish-room control on 16355.

The [closest Down attempt](candidates/closest-down.fm2) uses
the same early steering with a two-update A hold and the lip252
prefix. It has X2434.1875 and raw speed 27 before Down. The
input reduces raw speed to 26 and moves Mario to X2435.8125,
3/16 pixel short of the entrance and 1/8 pixel behind E017.
It enters on 16184 and begins playable fish-room control on
16354, matching R000.

The flat-ground model agrees with 13,915 observed updates. It
screens 2,501 distinct measured flat starts. Fifty-five passed
the generous position cut, and none reached X2436 across 6,920
modeled updates with Down as the final input. A separate full
flat-tail calculation from the verified 16173 landing reaches
at most X2434.9375. The model covers ordinary flat ground and
the declared input choices. A different collision, footing or
arrival state is outside its scope.

Pinned FCEUX replayed both selected movies from power-on through
16355 and matches all 26 overlapping native RAM snapshots. No
earlier fish room or displayed finish was measured. See the
[evidence](evidence.json) and [catalog script](catalog.py).

```sh
for label in fast-early-support closest-down; do
  QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
    python3 experiments/E105-eight-four-nearer-fish/verify.py \
    --movie "experiments/E119-eight-four-western-pipe-recovery/candidates/$label.fm2" \
    --out "local/experiments/E119/fceux-$label-001" --start 16163 --end 16355
done
python3 experiments/E119-eight-four-western-pipe-recovery/catalog.py
```
