# E167 · Search all final contact inputs from measured 1-1 stair approaches

Parent R000 starts playable 1-2 on 2486. The earlier section target is 2465,
conditional on the existing load sequence and the ending timer starting by
1816. The calibrated displayed finish is 17,868. E164's earlier stair route
reached the final floor five updates before E116, and its best measured flag
route tied E047's X3266.75 on 1413. The west edge of the castle collision is
integer X3267. A flag grab on 1289 can also profit from the clock having
decreased to 369 if the castle walk reaches the target on 1414.

E127's source recurrence covered E116's approaches. E164's controller
grids sampled the new approaches with fixed input patterns. This experiment
applies the full set of modeled local input classes to representative E164
poses. Its inputs can change the order of the flag base's background foot,
side, and rising shaft contacts while preserving or changing rightward
movement through the grab. The verified `HandleClimbing` resets integer X
and speed at the grab while keeping the position fraction. The automatic
castle walk then depends on that fraction and saved moving direction.

## Bounded test

Read the completed E164 stock and faster-surface native archives and pin
their milestone digests and selected original-start FM2s. On 1278 select
the two furthest distinct modeled poses in each measured descending height
and parent, drawn from movies that had early Y48 stair support. Require an
active small player at X3145.5 or farther right, Y145–176, and raw speed at
least 24. Maximum 24 initial poses. This set includes each retained height
from both routes and allows different subpixel/force starts at the same
height.

Check the E127 frame step against the E164 pinned early-floor and best-grab
observations. From the archived states, keep each distinct modeled pose and
all of E127's effective ground and airborne inputs through 1289. Keep the
same sufficient horizontal and final rising bounds as E127. Run each parent
separately with a one-million-state layer limit and a 12-million transition
limit. Hitting either limit marks that arm incomplete. Rank direct grabs
by the projected timer write, using the 48-update flag setup, measured
castle-walk model, and clock of 370 on 1288 or 369 on 1289. Replay by
timing and direction class when more than one contact qualifies. A changed
height or earlier contact also earns replay because the fixed castle
projection assumes Y164.

Reconstruct up to six selected complete controller histories from their
original-start movies and the model's masks. Include the closest available
pose as a diagnostic. Use the existing native harness with the common R000
prefix through 1048, a restored baseline control and an end at 2520. Verify
direct flag contact, actual castle task and timer writes, and playable 1-2.
The native batch is bounded by 12,824 advances. Retain representative
movies and certify an actual improved split from original start in pinned
FCEUX 2.8.0 (NTSC, original PPU) through the displayed axe and ending. All
second-controller inputs and original movie commands are preserved.

```sh
python3 experiments/E167-one-one-early-stair-input-screen/screen_contact.py check
python3 experiments/E167-one-one-early-stair-input-screen/screen_contact.py model
python3 experiments/E167-one-one-early-stair-input-screen/screen_contact.py replay
```

Keep exhaustive emulator results under ignored `local/experiments/E167/`.

## Reachability cut after the layer limit

The first model arm reached its one-million-pose cap on 1286. Keep that
result incomplete and repeat both arms with a more permissive terrain
model used solely for pruning. For each current pose, test the remaining
vertical updates with either A value. Permit later launches at any of the
three jump profiles, either valid floor snap at Y160 or Y176 whenever
the next sample is eligible, and a head response at all eligible rising
vertical samples. Also permit omitting each terrain response. A resulting
rising sample in Y162–167 keeps the real joint pose in the search.

The horizontal cut also allows two raw speed units of acceleration on
each later update up to 40, or a full extra pixel of rightward ejection
in an update with nonpositive speed. It grants the greater displacement
on each remaining update without deducting speed for the correction.
Neither bound changes the exact movement recurrence for retained poses.
Validate the vertical cut against the original-start low grab, retain
the same 24 starts and time horizon, and use the same per-arm caps.

```sh
python3 experiments/E167-one-one-early-stair-input-screen/screen_contact.py check --vertical-bound
python3 experiments/E167-one-one-early-stair-input-screen/screen_contact.py model --vertical-bound
python3 experiments/E167-one-one-early-stair-input-screen/screen_contact.py replay --vertical-bound
```
