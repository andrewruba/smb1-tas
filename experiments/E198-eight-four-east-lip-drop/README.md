# E198 · Turn from a no-jump drop at the 8-4 water pipe

R000 enters the water pipe on 16549, reaches playable water on 16719,
and finishes on displayed frame 17868. A saving needs the actual
water pipe latch by 16548 and playable water by 16718. Original-start
playback in pinned FCEUX decides the displayed axe timing and ending.

## Starting state and hypothesis

Use the exact E066 [east-lip movie](../E066-pipe-top-turn/candidates/far-lip.fm2)
through 16488. Mario is grounded at X3420.75/Y80 on the last supported
integer X of the pipe, moving right at raw speed 40. The next step can
set facing left while still supported and then begin a fall east of the
pipe without pressing A. In the verified Super Mario Bros. source,
`OnGroundStateSub` writes the facing direction, `X_Physics` doubles
friction when facing and moving directions differ, and `LRAir` skips
friction with neither direction pressed. The geometry sets the timing
of the first lower-floor contact. A brief coast can keep the speed needed
to advance the camera while leaving the stronger brake available.

E066's earlier no-jump drop with Left+B from 16489 reaches 16512 at
X3447.9375/Y128 and raw −6, with camera 3337 and the old destination.
Waiting until 16492 to begin Left+B reaches X3467.0 at raw +17 on the
same update with water selected. A short coast after the grounded
facing change can put the first loaded turn between those outcomes.
E185's finer comparison instead uses a jump from the west lip. Its
best loaded floor start is X3457/raw +10 on 16510 and the relaxed
deadline remains 1.375 pixels east of the water mouth.

## Bounded controller comparison

Use Left+B or Left+Right+B on 16489. There is no A in the changed
window. Continue Left+B through 16532, with an optional B-only coast
starting on 16490–16496 and held for two through eight updates.
Independently omit a second input change or use Left+Right+B once on
16501–16504. The simultaneous direction press preserves the game's
input and tests the walking-speed cap where it can affect the approach.
Keep original movie commands, controller 2 and all other rows.

There are 488 distinct configured schedules including one exact old
continuous brake, and two automatic parent checks. The ceiling is 38,048
advances.
Take read-only game observations on every edited update. Record loss of
the last pipe support, earliest lower-floor landing, actual water
selection, and the combined loaded floor turn. Assess each loaded floor
state through 16532 against E134's relaxed deadline calculation, which
grants a suitable landing and Down on 16548 and ordinary maximum braking
and running speed. Record the best pose on 16532 separately. Compare
the result to E185's measured recovery. An early floor state with a
relaxed projection at or west of X3404.9375, or a distinct pipe contact
near the deadline, earns a separately defined steering and pipe test.

Independently replay the best projected route from power-on in pinned
FCEUX 2.8.0 over 16488–16532, comparing all overlapping 2 KiB game RAM
samples with the native run. If a second route sets a distinct earlier
loaded floor, replay at most one representative of it by the same method.
Keep unselected traces and input movies in ignored `local/experiments/E198/`.

```sh
python3 experiments/E198-eight-four-east-lip-drop/drop.py check
python3 experiments/E198-eight-four-east-lip-drop/drop.py play
python3 experiments/E198-eight-four-east-lip-drop/drop.py inspect
```

## Observed drop and return test

All 488 configured schedules complete and reach the lower floor. The
game selects water in 194. The earliest reaches loaded ground on 16505
at X3457.9375/Y128 and raw +25, one update earlier than the earliest
E185 result. The projected leader is on the floor at X3453.8125 and
raw +19 on 16505, then selects water on 16509 at X3457.4375 and raw +12.
As in E185, the early projection grants better braking and acceleration
than any controller history yet measured. Straight Left+B through 16532
gives a best deadline projection of X3408.25, 3.3125 pixels east of the
mouth. There is no earlier pipe entry in this observation window.

Pinned FCEUX 2.8.0 confirms the [earliest floor](candidates/earliest-floor.fm2)
and [projection leader](candidates/projected-lead.fm2) from power-on.
Each matches all 44 overlapping full game RAM observations. The first
launch of the projection leader timed out before observations. A repeat
of the same movie using the offscreen Qt backend completed. [Compact evidence](evidence.json)

For the return check, use the first measured loaded floor state of each
of the 194 controller histories. Verify the ordinary grounded update
against the recorded follow-through in the earliest loaded, leading
early-projection and leading 16532 histories. Enumerate the horizontal,
B and Down masks without A while keeping the furthest-west X for each
equal frame and horizontal movement state. The floor model runs only
with water already selected, and assumes unobstructed terrain between
X3422 and X3506. Prune a state that would still be more than eight pixels
east of the mouth under the generous 16548 projection. Stop with an
incomplete comparison beyond 15 million updates or 150,000 states in a
layer.

For each takeoff on 16528–16533, select up to four launch profiles by
optimistic deadline position, distinct in raw horizontal speed and
facing and moving left at raw speed at least 19. Replay the exact ground
sequence, then use Left+B+A for four through eight updates. Hold Left+B
or B alone after release through 16547. Use Down alone or Left+B+Down on
16548 and Down alone on 16549–16550. This defines up to 480 distinct
schedules and at most 129,758 native advances including the original
prefix and two parent controls. Observe the actual vertical pipe latch
and playable water through 16723. Verify any early latch and arrival in
pinned FCEUX from power-on. A verified timing gain also requires an
earlier calibrated displayed axe and the completed ending.

```sh
python3 experiments/E198-eight-four-east-lip-drop/follow.py screen
python3 experiments/E198-eight-four-east-lip-drop/follow.py play
```

## Return outcome

The grounded calculation matches all 71 observed control updates and
completes 785,024 modeled updates. Three launch profiles qualify, one
on 16532 and two on 16533. All 60 prescribed return schedules complete.
None reaches Y80 ground support at the 16548 deadline. The westernmost
loaded pose is X3419.375/Y85, moving left at raw speed 24. It is 14.4375
pixels east of the mouth and receives a side correction on the next
update. No history latches the water pipe or reaches playable water
through 16723.

```sh
python3 experiments/E198-eight-four-east-lip-drop/drop.py inspect \
  > local/experiments/E198/findings.json
python3 experiments/E198-eight-four-east-lip-drop/catalog.py \
  | diff -u experiments/E198-eight-four-east-lip-drop/evidence.json -
```
