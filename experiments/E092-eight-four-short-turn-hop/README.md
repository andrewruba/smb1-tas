# E092 — Reverse in a short hop from the early 8-4 fish-room turn

R000 latches the water pipe on 16549, starts playable water on 16719
and displays the axe finish on 17868. E057 measures uninterrupted
2.5-pixel movement through the final room once Mario has accelerated.
The frame before the axe is 1.4375 pixels short. Test a route earlier
in 8-4 to obtain a full frame of lead before the final room.

E066's elevated route loads destination 2/0 much earlier, but the
tested leftward acceleration costs the lead. Its early floor-turn
movie is grounded at X3461.75 with raw speed +9 on 16512. It skids
to raw −2 on 16513 and is only at X3448.5625 with raw −19 on 16532.
E039's separate loaded-left movie is already at X3456.9375 with
raw −2 on 16512. E066 tested the late return jump from the earlier
turn with a mostly continuous Left+B acceleration schedule.

Try a short jump during the initial pivot. On the ground, a Right
or Left+Right input can change facing on the update before takeoff.
`OnGroundStateSub` updates facing from the horizontal input.
`JumpSwimSub` leaves it alone in this dry room. `X_Physics` doubles
the acceleration when facing and movement direction differ. A
short jump started around the pivot may keep the doubling when
Mario first moves left. The air cap can also hold him at raw −24,
and a jump could cost the favorable grounded skid or the required
camera load. Measure all three rather than assuming that faster
air acceleration produces a faster return.

## Fixed first-pivot check

Use the original-start E066 `early-floor-turn.fm2` and E039
`loaded-left-setup.fm2`. Both are pinned in the generator. Start
editing after 16492. For E066, begin Left+B on 16493, 16494 or
16495, inheriting all earlier movement. For E039, retain its early
approach until the takeoff preparation. For each parent and brake
schedule, jump on 16503–16513 with Left+B+A for one through four
updates, then hold Left+B through 16534. On the update before the
jump either retain the approach input or press Right, Left+Right,
or Left+Right+B. Deduplicate identical controller histories and
exclude byte-identical controls. The resulting grid has 528 E066
and 176 E039 histories. The two batches have a combined ceiling of
62,720 native updates including the original prefixes and restored
controls.

Observe the first actual water destination load, usable leftward
ground contact, and first state with raw speed at least 25 to the
left. Observe every pose from 16520 through 16534. A grounded
candidate needs enough time to jump to the Y80 pipe top and to
reach X3404.9375 or farther left by 16548. Even at immediate full
speed, a frame-f state needs `X - 2.5 * (16548 - f) <= 3404.9375`.
Use this as a necessary position check, with actual vertical state,
facing, and the destination. Compare the candidate against the
observed R000 f16532 approach at X3443.25, raw −26. A promising
contact earns a separate return-jump and Down-input family.

Score any retained return through the real 2/0 transition and
playable water. Verify an earlier calibrated displayed axe and the
ending from the original start in pinned FCEUX before promotion.
The stock game, controller 2, and original reset command are
preserved. Generated configs and bulk observations remain under
ignored `local/experiments/E092/`.

```sh
python3 experiments/E092-eight-four-short-turn-hop/pivot.py --check
python3 experiments/E092-eight-four-short-turn-hop/pivot.py e066
python3 experiments/E092-eight-four-short-turn-hop/pivot.py e039
```

## Carry the measured lead onto the water pipe

All 704 first-pivot histories completed. The best E066 one-update
hop completes its leftward landing on 16532, X3437.3125/Y128 with
raw speed −24 and facing 3. Left+B on 16533 yields raw −26 at
X3435.6875/Y128. R000 is at X3441.625 at the same raw speed on that
frame. Moving the next jump onto the saved 5.9375-pixel lead could
hit the east side before Mario's left side probe clears the pipe top.
The verified side probe is X+2/Y+24. At integer X≤3421 that probe
can contact the top row when its Y is 112 or greater. Releasing Left
or applying a short Right+B brake during the ascent may fit that
clearance while still leaving enough leftward position for Down.

Continue from five exact exports in the [return generator](pipe.py).
Use the earliest E066 landing on 16532, three other E066 positions or
facings on 16533, and the distinct E039 landing on 16533. Try a fresh
jump on every later update through 16536. Use Left+B on preceding
grounded updates and either keep it or replace the one just before
takeoff with Right when the branch allows. Hold A 3–7 updates. From
the new takeoff, try no steering change, neutral steering for the
first 1, 3 or 5 updates, or Right+B for the first 1–4 updates.
Apply Left+B afterward, preserving the chosen A hold. Use Down
alone on 16548–16550. All remaining rows, the second controller and
the reset history are inherited from the exact export. The five
batches contain 1,080 changed histories and allow at most 298,766
native updates including their prefixes and controls.

Score the actual water pipe latch, playable water and the movement
on frames 16544–16550. This is a bounded test of the faster turnaround,
its ascent around the east wall, and its conversion into an earlier
transition. For a timed gain, retime the inherited water and final
room inputs against the measured playable-water split, then replay
through the displayed axe and ending from power-on in pinned FCEUX.

```sh
for seed in early facing-right facing-both later-brake e039; do
  python3 experiments/E092-eight-four-short-turn-hop/pipe.py "$seed"
done
```
