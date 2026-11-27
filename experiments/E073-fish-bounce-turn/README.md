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
