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
