# E073 · Use a rising Cheep Cheep on the 8-4 turnaround

## Hypothesis and objective

The parent is R000. The third room of 8-4 begins with active control at
16354. The baseline clears the water pipe going right, advances the
camera to 3345 on 16515 to select destination 2/0, then returns left
to enter the pipe at 16549. Water control starts at 16719 and the
calibrated displayed finish is 17868.

[E065](../E065-minimum-a-late-contacts/README.md) independently
verified a different way to get onto this pipe. A rising fish below
Mario gives him a new upward arc, and the selected donor uses one
such contact from Y96 to reach Y80 support on the right lip. The
donor is much slower overall. The new idea is to bring one such
support onto a competitive turnaround by shifting when the
first two fish use the game's spawn tables. This could replace the
baseline's grounded return jump and allow Mario to reach the pipe
on a different trajectory. An earlier water arrival and an
original-start calibrated finish before 17868 remain the gates.

In the archived R000 observations, the slot 0 fish first appears at
16437, X3453/Y248, about 160 pixels ahead of Mario. Slot 3 first
appears at 16453, X3301/Y248, behind Mario. The third fish first
appears at 16525 and is too low to supply the donor's Y96 contact
by the return deadline on that trajectory. The E065 high donor
contact occurs 35 updates after its fish's birth. It takes seven
more updates to reach the right lip of the pipe and 21 to enter.
Taken as a transfer hypothesis, this suggests a viable fish should
appear by 16492 and rise close to a leading approach. The actual
contact and turnaround would need separate measured evidence.

The verified source routines are `AreaFrenzy`, `InitFlyingCheepCheep`,
`MoveFlyingCheepCheep`, `PlayerEnemyCollision`, and `EnemyStomped`.
Initialization selects the interval, offset and fish speed using
the frame's existing pseudo-random bytes, the allocated enemy
slot and the player's horizontal speed. Changing the ground
approach can change the spawn frame or speed class. Stomping changes
Mario's vertical speed without adding horizontal motion.

## Fixed spawn pilot

Branch from the complete R000 movie after 16425 at X3263.25/Y96,
grounded at raw 40, camera 3151. Change only controller 1 until
16472. In each of the following histories, hold Right+B except
during the specified approach pulse.

- Start on any frame 16426–16435 and hold Left+B or Left+Right+B
  for 1–10 updates.
- Start in the same window and hold B alone for 1–6 updates.
- Hold Right+B throughout as an additional comparison.

There are 261 changed policies, one automatic baseline and one
restoration check, a cap of 28,786 native updates and 7,860
event-context snapshots. Record actual ID20 births by slot,
with active flag, newly rising speed and Y248, plus full snapshots
around the births. The first batch diagnoses whether a changed
trajectory gives close and timely fish around the outbound or
return path. A leading trajectory earns a separate bounded
contact test. This pilot stops before the turnaround and makes
no pipe or finish claim.

```sh
python3 experiments/E073-fish-bounce-turn/spawn.py
python3 scripts/try_inputs_v3.py --config local/experiments/E073/generated/fish-spawn.json \
  --out local/experiments/E073/fish-spawn-001
```

The [definition](definition.json) pins original movie, verified source,
old reference traces, harness and generated input set. Keep the full
observations and unselected movies in ignored `local/experiments/E073/`.

## Measured birth and high approach

The spawn job completed 262 logical episodes and one restoration
check. Its milestone condition used entrance 12, the ready-room
value seen on 16354, but the prospective entrance field is already
1 by the spawn window. The late-run diagnostic's X range also
exceeded the possible position within its window. The milestone
log therefore contains no rows. The fixed full-RAM trace contains
each relevant frame. Re-read that trace with live room, slot ID,
birth Y and rising speed checks to measure the actual births.

The observed spawn changes include several new trajectories. The
closest useful positive result is `both16435-h3`: Mario is
X3290.25/Y96 at raw speed 24 on 16437, and slot 0 appears at
X3402/Y248 with raw horizontal speed 12. Its birth position is 51px farther
left than the stock fish, and it moves at 0.75px per update. At 16463 Mario is again grounded
at speed 40, X3347.25/Y128, 11px behind R000. The nearer fish is
a candidate for a high contact from the pipe lip rather than a
lower-floor stomp. Birth relocation alone has no measured time gain.

From unchanged R000 after 16435, test supplying the same speed class
with a shorter later preparation. Use Left+Right+B on 16436 only,
16436–16437 or 16437 only. Then try a fresh A on 16453–16467
inclusive, held for 4, 6, 8, 10, 12, 14 or 16 updates. Right+B fills
the other rows through 16491. The 315 histories and two controls
are capped at 34,187 updates and 4,740 context snapshots.
Observe the nearer fish birth and normal Y80 support on the near
side of the water pipe. A support useful for contacting the
rising fish can justify a separately defined launch and return.
This pilot corrects the mutable entrance predicate for the actual
observation window.

```sh
python3 experiments/E073-fish-bounce-turn/support.py
python3 scripts/try_inputs_v3.py --config local/experiments/E073/generated/fish-support.json \
  --out local/experiments/E073/fish-support-001
```
