# E350 · Connect fresh 4-2 roof jumps directly to the pipe return

E122 reaches the World 8 pipe on 7711. A correct earlier latch on
7710 could reach playable 8-1 on 7912. An actual split and calibrated
axe replay from the original start are the timing goals.

Use the pinned E122 warp lock on 7596, X882.0625/Y32, raw and cached
eastward speed 40, camera X770 and warp control 6. E345 and E348
compare no-jump run-offs. E313, E315, E330 and E338 compare fresh
jumps and steers drawn from bounded controller schedules. A direct
fresh jump whose first grounded state is a pipe could combine a
different falling lip geometry with a better turn.

The verified dry jump code chooses vertical speed −5 or −4 and fall
force 144, 96 or 112. The first release of A while rising uses the
fall force. A subsequent press cannot restore the rise force during
the same jump. At the first downward sample in Y32–36, overlapping
the roof with either foot would cause a normal Y32 reland. A direct
drop therefore needs integer X at least 957 on that sample. Skip
paths that touch the roof and reland before the pipe, and independently
bound any branch going far enough east to hit the east wall.

## Bounds

1. Check the E313 movement model against the pinned E122 lock and
   support, plus the E315 fresh-hop controls. Check the loaded E025
   geometry and the modeled roof-height samples against the verified
   `JumpSwimSub`, `DoFootCheck` and `DoPlayerSideCheck` order.
2. Compare all 96 walking, standing and running continuous-hold
   choices from 1 to 32 updates. Permit every launch date after lock
   up to the necessary return deadline. For the first downward
   roof-height sample, bound the farthest available X by raw speed,
   using E342's relaxed ground transitions until launch and an
   airborne speed change of at most two raw units per update after
   launch. Grant the most favorable force and facing. Slow air may
   move at no more than raw magnitude 24. For running air, grant the
   wider raw cap when doing so is favorable. Include any returnable
   sample with integer X at least 957 and west of the east wall.
3. Share identical vertical collision profiles from that sample to
   first pipe-height contact. Advance the admitted positions and
   speeds with E342 feet-before-sides geometry and generous velocity
   transitions. Retain the earliest arrival at equal movement and
   vertical state. Reject an ordinary roof reland. Give the return
   every favorable step to X812.9375 or less through 7710. Count
   supports and bypasses separately. Limit the relaxed stage to
   45 million checks and 120,000 distinct states per layer, reporting
   any unfinished profiles. An admissible horizontal bound may
   eliminate states that miss the mouth even with an immediate
   favorable return.
4. If a profile passes, run an exact movement comparison targeting
   its launch classes and dates. Vary ground input before takeoff and
   independent Left, Right, simultaneous Left+Right or neither in the
   air, with distinct movement phases retained up to 35 million checks
   and 150,000 states per layer. Compare up to 16 native playback movies
   for the closest distinct outcomes and pin at most two meaningful
   contacts from the original start in FCEUX. A verified earlier World
   8 latch needs both the actual playable split and a complete
   original-start timing replay. Preserve all controller 2 input and
   commands. Keep model dumps under ignored `local/experiments/E350/`.

## Result

The direct fresh-jump comparison found no World 8 pipe route by 7710
from the pinned E122 lock. The movement model matched 70 updates of
the unchanged movie and 70 updates of each pinned E315 control. In
the falling-lip control, the first downward roof-height sample is
X957/Y32 on 7626 and the player remains airborne. The other control
reaches X954.375/Y32 on 7625 and relands on the roof.

The earliest possible downward gate is 7626 at the raw cap. A gate
later than 7652 leaves too little distance to reach X812.9375 before
7710 at that same cap. The verified ceiling clearance and the necessary
west-and-back distance keep departure and ascent in the open roof band.
Holding A for 33–35 updates in the medium-speed class produces gates
no earlier than 7653. The other two classes stop using rise force by
update 32. The separate wall bound projects X814.25 on 7710, even with
the earliest wall turn and favorable retreat.

The relaxed pass collapsed 96 jump choices into 26 distinct falling
collision profiles. Four admitted a gate, and two projected a pipe
support within the deadline in 1,155,037 movement checks. The best of
these grants X957 at raw +10 on 7632 and support at X938 on 7656, with
a projected X806.5 on 7710.

The follow-up used exact horizontal movement states for ground, launch
and air. It kept the easternmost X at each identical horizontal phase
on the unobstructed approach and admitted every lesser X that the
relaxed pass allowed. This grants positions even when a specific input
sequence cannot reach them. For the descent, it tried the four independent
horizontal masks with exact foot and side collision order and granted
the most favorable modeled retreat after first pipe height. It completed
all 100 relaxed-qualified launch and fall combinations in 21,875,611
movement checks. Of those, 73 admitted at least one horizontal gate phase.
None reached a deadline-compatible first support or bypass. The largest
layer was 73,719 states. With no qualifying controller route, the outcome
is a bound with pinned model controls and no new timing replay.

The bound covers a single fresh jump from this specific lock, followed
by a direct fall east of the roof. Earlier altered lock positions and
routes that first reland on the roof remain outside the comparison.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
mkdir -p local/experiments/E350
python3 -B experiments/E350-four-two-direct-roof-jumps/jump.py screen \
  > local/experiments/E350/relaxed-bounds.json
python3 -B experiments/E350-four-two-direct-roof-jumps/jump.py exact \
  > local/experiments/E350/exact.json
python3 -B experiments/E350-four-two-direct-roof-jumps/jump.py report \
  | diff -u experiments/E350-four-two-direct-roof-jumps/evidence.json -
```
