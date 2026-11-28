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

In verified PRG0, `X_Physics` can use B to select running
friction even in the air when the requested direction agrees
with the moving direction. Cached speed at least 25 selects
the high jump and maintains the running cap in flight.
E103 uses bare Right through the fall and its first short
jump. E028 tests continuous B after six initial Left holds
and restores the stock tail on 707. Moving when B first
takes effect can retain a low enough X for a clear launch
while supplying running speed before the jump. A fast
first shelf landing could support a different exit descent.

## Fixed first jump screen

Branch after 655 in the exact original-start R000 movie.
Press Left for 3–14 updates, then Right. Start holding B on
the first Right update at or after 659, 669, 677, 683, 687,
or 690. Start the jump on 690 or 691 and hold A for 1, 2, 3,
4, 6 or 9 updates, using the same Right and B schedule.
Use controller 1 edits only and preserve every original
movie command and controller 2 input. Run to 724 with
the automatic R000 control and restoration comparison. The
840 unique changed histories allow at most 58,753 updates.
Observe the bottom launch, side contacts and actual Y128
shelf support, plus raw speed and facing after landing.
Define a continuation only from selected measured states.

```sh
python3 experiments/E158-one-one-running-shelf/scout.py --check
python3 experiments/E158-one-one-running-shelf/scout.py
```

Candidate dumps and traces stay in ignored
`local/experiments/E158/`.
