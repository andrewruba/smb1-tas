# E158 · Jump onto the 1-1 bonus shelf at running speed

R000 starts the bonus room on 655 at X24/Y48 with zero
horizontal speed. It lands on the bottom at 689, takes a
walking-speed jump to the coin shelf and lands at X61.375
on 707 with raw speed 24. It enters the sideways exit on
766 and resumes surface control on 1048. The experiment
targets an actual pipe entry by 765 and then the measurable
playable 1-2 gate on 2465. The full-run benchmark is 17,868
displayed frames and an improvement requires original-start
replay in pinned FCEUX 2.8.0.

In verified PRG0, `X_Physics` checks B and the running
timer on the ground. Airborne cached speed below 25 skips
that check. Cached speed at least 25 selects the high
jump and maintains the running cap in flight. The early
E103 group tested a walking jump on 690–692 and the later
running group started on 696–702. A running jump can reach
a descending sample at Y128 on its fourteenth update if
A is held for seven. That can land a 692–695 launch on
705–708 if Mario gets over the wall without losing speed.

## Fixed first jump screen

Branch after 655 in the exact original-start R000 movie.
Press Left for 0–6 updates, then Right through the first
floor landing on 689. Run on the bottom starting 690 and
try one of five patterns before the jump. Use Right+B
throughout, use Left+Right+B on the first or last update,
alternate Left+Right+B with Right+B, or press Left on the
last update. Start Right+B+A on 692–695 and hold A for
6, 7, 8, 9, 10 or 12 updates, then hold Right+B through 724.
The 798 unique changed histories allow at most 55,855
updates including the automatic control and restoration
comparison. Preserve all original commands and controller
2 inputs. Observe the bottom launch, shelf-side contacts
and actual Y128 support, plus raw speed and facing after
landing. Define a continuation only from measured states.

```sh
python3 experiments/E158-one-one-running-shelf/scout.py --check
python3 experiments/E158-one-one-running-shelf/scout.py
```

Candidate dumps and traces stay in ignored
`local/experiments/E158/`.
