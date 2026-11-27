# E115 — Land on the first 8-4 middle step from the opening hop

R000 enters the first 8-4 pipe on 15747 and starts the second room on
15917. To enter one update earlier, Mario must reach X276 after the
maze loop instead of R000's X273.5625 on 15746. The loop preserves
the local pipe alignment, and the player runs at 2.5 pixels per update
from 15263 to the pipe. E076's direct lava jump already keeps that line.

At 15223 Mario starts at X40/Y80, grounded, with zero horizontal speed.
E034's no-hop departure misses the Y96 middle ledge by 0.4375 pixels
on 15251. The lead tested here is a different contact with that ledge.
The original short hop starts on 15225 and crosses X61 before descending
to the middle step. A hop on 15224 or a brief in-air adjustment after
15225 could land there earlier than the no-hop descent. Keep enough
horizontal speed to turn the earlier support into a running departure.

The retained E025 map has stair tops at Y112, Y128, Y144 and Y160 through
X47, 63, 79 and 95 respectively. A small Mario's left foot is at X+3.
Grounded Y96 therefore needs Mario X below 61. Read `CheckForJumping`,
`JumpSwimSub`, `OnGroundStateSub`, `X_Physics` and `LandPlyr` in the
verified PRG0 listing. The first grounded frame's facing update affects
friction on the next airborne update. A forward lead of at least
2.4375 pixels at equal capped speed is the first timing gate. A shorter
jump or earlier landing is a setup observation on its own.

## Fixed controller search

Use the original-start R000 movie through 15223. The first family jumps
on 15224 with neutral, Right, Left, or Left+Right. The second uses
Left+Right, Left, Right, or Right+B on 15224, then Right+A on 15225.
Hold A from the chosen launch for one to four updates. Use Right+B
on later updates unless replaced by a brief coast or brake.

For each launch, use an uninterrupted rightward control and overlay
one neutral or Left pulse starting on 15227, 15230, 15233, 15236,
15239, or 15242 for one to four updates. Preserve the chosen A hold.
Resume Right+B through 15275. The first launch reported the V2 trial
limit before any gameplay. Run the same 1,568 distinct changed histories
in two batches of 784. Each batch has a parent episode and restoration
check, with 56,095 emulated updates per batch. Controller 2 and movie
commands are inherited.

Record first Y96 support and full-running speed, and compare exact X
against R000 through 15275. Check whether a promising support can
reach the ordinary earlier pipe alignment, even with optimistic
acceleration. Independently replay a selected earlier middle-step
support in pinned FCEUX. A competitive displacement earns a separately
defined continuation to the actual second room and calibrated finish.

```sh
python3 experiments/E115-eight-four-first-middle-step/scout.py direct --check
python3 experiments/E115-eight-four-first-middle-step/scout.py prepared --check
python3 experiments/E115-eight-four-first-middle-step/scout.py direct
python3 experiments/E115-eight-four-first-middle-step/scout.py prepared
```

Full trial dumps stay under `local/experiments/E115/`.
