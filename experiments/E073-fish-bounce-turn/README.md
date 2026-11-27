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

The pipe approach completes 316 episodes and one restoration check.
The defined birth check finds 210 changed launches with the nearby
fish. The pipe-support check records 63 matches, and 42 have both
events. The selected one applies Left+Right+B only on 16437 to
obtain the closer fish, then starts a running jump at 16454 with
A held ten updates. It lands on the left lip on 16476 at
X3381.8125/Y80 and raw speed 40. At that moment the selected fish
is at X3433.25/Y94 and still rising. The early jump phase
reproduces the ground and pipe approach with a different fish
position. The stock route had no fish in that corridor.

## Launch from the lip to meet the rising fish

Use the selected native movie through 16476. The fish moves right
at 0.75px per update while Mario can move at 2.5px per update. The
full-speed horizontal gap closes near 16505 if the two paths
remain uninterrupted. By that time the fish is high, so the
fresh launch from Y80 targets a contact near the ceiling. The
ceiling spans the entire interval and can change the launch
height. The jump must also clear the pipe's Piranha.

From the observed support, test a fresh A on 16477–16481 with
holds 1, 3, 5, 7, 9, 11, 14, 18 or 23. Test with or without a
one-update grounded Left+B preparation wherever that update fits
after the branch. Right+B is the default. The horizontal
continuations are uninterrupted Right+B, Left+B beginning
16491/94/97/16500/03, or three Left+Right+B updates beginning
16493 or 16496 followed by Left+B. The A hold overlaps the turn
where specified and keeps the simultaneous directions.

Run 648 changed histories and the usual two controls through 16530.
Caps are 51,576 native updates and 16,225 context snapshots.
Detect the actual stomp by transition of the chosen slot ID20
state from 0 to 32 and Mario vertical speed to −3. Also observe
live water selection and leftward return state. A contact is
useful for a timing continuation only if its later horizontal
and vertical states can supply a correct pipe entry by 16548.
The initial contact family stops before the normal pipe entry.

```sh
python3 experiments/E073-fish-bounce-turn/contact.py
python3 scripts/try_inputs_v3.py --config local/experiments/E073/generated/fish-contact.json \
  --movie experiments/E073-fish-bounce-turn/candidates/near-fish-lip.fm2 \
  --out local/experiments/E073/fish-contact-001
```

The near-lip family completed 649 logical episodes and a passing
restoration check. It recorded 360 accepted jumps, 189 live water
selections and 162 loaded leftward states. No policy stomped the
selected fish. On the short 16478 launch, one early close pass at
16498 placed Mario at X3436.8125/Y44 and the fish at X3449.75/Y42.
The gap was still 12.9375px. By the later horizontal overlap, the
surviving early launches had already fallen below the fish.
The late near-lip launches collided with the Piranha.

## Launch from the opposite lip

A second retained support comes from the 16461 launch with A held
16 updates. It clears the plant and lands beyond it on 16490 at
X3416.8125/Y80, raw 40. The same slot0 fish is already at
X3443.75/Y58, so this later departure starts only 26.9375px away.
A running launch can bring Mario near it around 16500–16504.
Unlike the near lip, he can reach his highest point as this gap
closes. A ceiling bump could change whether the enemy overlap
happens on a rising or descending update. This is a different
contact prediction, with state and route payoff still to measure.

From that exact original-start movie after 16490, test a fresh
jump on 16491–16493 with A held 5, 7, 8, 9, 10, 12, 16 or 24
updates, with or without one grounded Left+B preparation when
that frame fits. Otherwise use Right+B, switch to Left+B on
16497/16500/03/06/09, or switch to three frames of Left+Right+B
on 16497/16500/03 before Left+B. Hold A across the direction
change where the defined inputs overlap.

The 360 changed histories and two controls end at 16535.
Caps are 32,780 native updates and 9,025 context snapshots.
Track the far-lip jump, actual fish stomp, water selection and
leftward motion. A surviving loaded contact must still leave
time for the required X3396–3404/Y80 pipe entry by 16548.
A separate tail would confirm that criterion if reached.

```sh
python3 experiments/E073-fish-bounce-turn/corner.py
python3 scripts/try_inputs_v3.py --config local/experiments/E073/generated/fish-corner.json \
  --movie experiments/E073-fish-bounce-turn/candidates/near-fish-far-lip.fm2 \
  --out local/experiments/E073/fish-corner-001
```

The far-lip family completed 361 episodes. It recorded 216 accepted
jumps, 162 correct water selections and 139 loaded leftward states.
It reached horizontal overlap, but no stomp. For example, the
full-speed launch on 16491 with A held eight updates is at
X3441.8125/Y37 on 16500, with the fish at X3450.5/Y41. Mario's
rising contact enters the death routine. A shorter 16492 jump
passes underneath and remains alive at X3451.8125/Y38 on 16504,
when the fish is at X3454.25/Y33.

## First overlap after a ceiling bump

The far-lip result isolates the useful contact change. The full
jump overlaps the fish too early, before its head can meet the
ceiling. The short jump then clears beneath the enemy. An
earlier temporary brake can delay the first overlap while
keeping the higher arc. The attempt seeks an even collision
update after the ceiling has reversed the jump's vertical
speed. It preserves the same exact far-lip input prefix.

Try jumps on 16491 or 16492 with A held 8, 12 or 16 updates.
Choose Left+B or Left+Right+B starting on 16493–16496 inclusive,
hold it for 4, 6, 8 or 10 updates, and resume Right+B afterward.
Apply A across those masks where held. This yields 192 changed
histories and two controls, through 16532. The limits are 24,638
native updates and 3,860 context snapshots. Observe high
descent, actual slot0 stomp, and whether camera selection can
still be reached with time to turn.

```sh
python3 experiments/E073-fish-bounce-turn/ceiling.py
python3 scripts/try_inputs_v3.py --config local/experiments/E073/generated/fish-ceiling.json \
  --movie experiments/E073-fish-bounce-turn/candidates/near-fish-far-lip.fm2 \
  --out local/experiments/E073/fish-ceiling-001
```

The first ceiling approach completed 193 episodes. Every changed
history met the rising fish before reaching the ceiling. The
brake delayed the first contact from 16500 to 16502 in 18 cases.
The other 174 still entered the death routine on 16500.

A grounded facing change can increase the later airborne brake.
Use the same far-lip input movie through 16490, apply Left+B on
16491, then launch with Right+B+A on 16492. Test A holds 6, 7, 8,
10 and 14, and Left+B or Left+Right+B braking from 16493–16496
for 5, 7, 9 or 11 updates. Return to Right+B after the brake.
The limit is 160 changed histories, two controls, 23,294
native updates and 3,220 context snapshots. Use the same event
predicates and 16532 endpoint. This tests the delayed overlap
using a different grounded state carried into the jump.

```sh
python3 experiments/E073-fish-bounce-turn/ceiling_prep.py
python3 scripts/try_inputs_v3.py --config local/experiments/E073/generated/fish-ceiling-prep.json \
  --movie experiments/E073-fish-bounce-turn/candidates/near-fish-far-lip.fm2 \
  --out local/experiments/E073/fish-ceiling-prep-001
```

The facing-prepared family completed 161 episodes with its
restoration check. Ten changed inputs stomped slot0 at 16504.
The fastest-X contact is X3446.1875/Y28, rightward raw speed36,
camera3334, in the 16492 launch with A held ten updates and the
16493–16499 brake. The fish is X3453.5/Y32 when its state changes
to 32 and Mario's vertical speed changes to −3. Mario's head
then meets the ceiling again. The other retained cases hit on the
same update at X3444.4375/raw24 and X3444.0625/raw20.
All three select water if they keep moving right, first on
16509 or 16513. These are new original-start transition states,
with later return still to verify.

## Measure the return and independently replay the bounce

Use all three retained movies through their common contact at 16504.
Coast with B or hold Right+B before a Left+B turn on
16505–16514 inclusive. Then either let the rebound fall without a
new jump, or try a return jump on 16530–16534 or 16536 with A held
5 or 8 updates. Include one Right+B preparation immediately
before each new jump. Use either the observed crossing with no
Down edit, or Down+B alone from 16548 through 16562. All other
edited rows through 16562 are Left+B. The horizon is 16755.
This gives 520 explicit entries, 495 distinct movies including
the automatic control, and one restoration replay per starting
movie. The combined native caps are 442,578 advances and
39,075 event-context snapshots.

Observe actual water-pointer selection and leftward motion, the
Y80 near-center support interval, pipe entry, and correct playable
water. Contact before 16549 and water before 16719 warrant a
full-run repair and displayed-finish verification. The companion
pinned FCEUX replay uses the exact retained highest-speed bounce
through 16532. It verifies the fish state and player bounce across
19 native comparison frames using the pinned E028 read-only observer.

```sh
python3 experiments/E073-fish-bounce-turn/returning.py
python3 scripts/try_inputs_v3.py --config local/experiments/E073/generated/fish-return.json \
  --movie experiments/E073-fish-bounce-turn/candidates/ceiling-bounce.fm2 \
  --out local/experiments/E073/fish-return-fast-001
python3 experiments/E073-fish-bounce-turn/observe.py
```

Run the same native return configuration for `ceiling-bounce-walk.fm2`
and `ceiling-bounce-slow.fm2` in the defined walk and slow output
directories.

## Verified bounce and return outcome

Pinned original-start FCEUX reproduced the selected high contact.
All 38,912 CPU RAM byte comparisons across 19 frames match the
native run. On 16504 the previously live fish changes to defeated
state32 and Mario's vertical speed is −3 at X3446.1875/Y28. The
bounce is a demonstrated controller-only route interaction.

The three return jobs completed 1,563 logical episodes and all
three restoration checks. None supplied Y80 pipe support in the
entry interval through 16562. The best loaded position
at the 16548 cutoff was X3435.6875/Y94 with leftward raw speed24.
That is 30.75px to the right of the latest subpixel in the pipe
entry interval. The faster bounce approached from further right
and had X3454.5 at the same cutoff. None of the tested
continuations reached playable water by 16755. The relocated actor
provides a new bounce route but the high outbound contact leaves
too much return travel in these histories.

The [catalog](catalog.py) reproduces the full birth and contact
observations from the pinned local input runs, validates both
actor and player state in the independent replay and checks
the complete return summaries. See [compact evidence](evidence.json).
R000 remains the only project record at 17,868 displayed frames.
