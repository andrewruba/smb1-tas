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

## Verified outcome

The initial stock and faster-surface arms each reached the layer cap on
1286 after 5,768,062 and 5,620,660 modeled updates, respectively. The
reachability cut retained the verified E164 grab and all 13 saved E127
direct-contact leaders when checked separately. Both revised arms
completed through 1289. The stock arm evaluated 4,615,000 updates and
found 13 distinct contact classes, all Y164 on 1288 or 1289. The
faster-surface arm evaluated 4,054,052 updates from its 12 measured starts
and found no direct contact. The delayed 1289 contacts all retain leftward
movement and their best projected six-interval timer write ties 1817.

The [closest contact](candidates/closest-contact.fm2) takes the E164 stock
Y149 approach on 1278 and uses a different input sequence at the base.
Native and pinned original-start FCEUX both observe its rightward grab
at X3161.4375/Y164 on 1288. The castle probe reaches X3266.75 on 1413, a
quarter pixel before the threshold. Both replays register castle task 2
on 1414, the timer on 1817, and playable 1-2 on 2486. The four stored
native milestones match the pinned replay across all 2,048 RAM bytes.
The separate full playback ties the displayed axe on **17,868** and
reaches the later ending on 18,757. The three finish images match E001.

The complete revised screen covers the selected 24 observed poses and
the stated local input domain. An earlier setup, other starting height
or a different route remains outside this experiment.

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 experiments/E105-eight-four-nearer-fish/verify.py --movie experiments/E167-one-one-early-stair-input-screen/candidates/closest-contact.fm2 --out local/experiments/E167/fceux-contact-001 --start 1278 --end 2490
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 scripts/measure_timing.py --movie experiments/E167-one-one-early-stair-input-screen/candidates/closest-contact.fm2 --out local/experiments/E167/fceux-finish-001 --limit 19000
python3 experiments/E167-one-one-early-stair-input-screen/catalog.py
```

[Compact evidence](evidence.json) · [Results](results.csv)
