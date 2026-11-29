# E266 · Join earlier 4-2 roof departures to the corner contact model

Use E122's pinned World 8 route through the correct source pipe on 7161
and warp-room control on 7236. It enters the World 8 pipe on 7711 and
playable 8-1 starts on 7933. A correct pipe latch on 7710 could catch
the measured earlier interval and start playable 8-1 on 7912. Time any
actual earlier playable split and verify the displayed axe from power-on
before counting a full-run gain.

## Starting state and search bounds

Start at the E122 warp activation on 7596, X882.0625/Y32, raw speed 40,
stored force 72 and camera X770. Reproduce the exact E131 grounded
no-jump releases through 7632, at most 40 million grounded advances,
before applying the validated E145 roof-corner step. E131 rejects all
contacts during its seven fall policies. E145 grants independent
horizontal masks and the real invalid-foot and side responses but uses
only the 912 recorded E132 releases. A different release can change
the force and movement on the short interval where a westward foot
correction is possible.

Compose the two searches over the E131 release states. Merge only
identical movement and collision states on the same frame. Allow all four
E145 horizontal masks until the Y56 side clearance, then the inherited
E145 Left-to-support continuation, through 7662. Stop at roof reland.
Use a documented admissible position filter if needed and record covered
release classes, expansion count, and any interrupted scope. Cap the
first pass at one million retained corner states in any frame and 60
million modeled corner advances. Preserve the verified E122 and E118
clean/contact model comparisons. Prioritize release intervals with
enough remaining time to reach X812.9375 on 7710 under the generous
two-raw-units-per-update return projection. Slow roof relands, fresh
roof jumps, and the extra E132 upstream force lineages are outside this
comparison.

Replay a strongest new clean/contact state in pinned FCEUX if it improves
the archived comparator or qualifies for an earlier pipe. Keep model
output and full traces under ignored `local/experiments/E266/`. A model
landing or projected return alone does not measure a playable gain.

## Late release follow-up

For the 7631–7632 cohorts, screen with a tighter source-derived release
bound. Before Mario first reaches nonpositive horizontal speed, dry
friction can remove at most two raw units per frame. The only possible
right-wall reset in the first fall requires X979 from a release at most
X959.4375. It cannot happen in fewer than eight updates and leaves
X978 or farther east. Even granting instant raw −24 for the rest of
the fall and instant running speed from the first pipe-height update,
that reset reaches no farther west than X820.5 or X823 at the deadline,
respectively. Confirm the release-state invariant, minimum fall duration,
and open columns against the pinned geometry before using the cut.

Charge compulsory eastward movement until the relaxed speed reaches
zero. Then grant one immediate extra pixel west and the existing
maximal dry-air and supported return speeds in the position bound.
Keep the same individual controller masks and exact corner step for all
surviving roots. Recheck that the earlier known E122 fall survives the
cut. The additional budget is 30 million corner advances and one million
states per frame. Report complete and partial frame cohorts separately.

## First pass

Both archived models reproduced their original-start FCEUX comparisons.
The corner model matched 28 clean and six contact updates. The cutoff
retained every E122 control pose from its first roof departure through
the frame before right-pipe support.

The cutoff compares each airborne state against the archived relaxed
deadline position of X813.75. To give a westward lower bound, grant an
immediate reset of any positive raw speed, up to two raw units of
leftward acceleration per update, and at least one pixel of westward
movement even when that speed is smaller. In ordinary dry air, the
east-to-west reversal passes cached speed below 25 and then cannot
accelerate past raw −24. Grant raw −40 if the current state is already
faster than −24. Apply the two-unit return projection after the
earliest Y128 check, even when the actual path would miss the support.
This keeps paths that could tie the archive. A roof reland ends the arm.

The grounded pass reproduces all **797,681** E131 releases in
**5,964,018** advances. From those, all **498,835** releases on
7626–7630 complete their corner comparison in **51,388,178** advances.
None can match the archived X813.75 projection. The remaining
8,611,822 advances examine part of the 182,731-root cohort on 7631
before the total reaches 60 million during update 7637. The 116,115
releases on 7632 are outside this completed pass. No candidate was
exported or timed.

```sh
python3 -B experiments/E266-four-two-roof-release-composition/compose.py check
python3 -B experiments/E266-four-two-roof-release-composition/compose.py screen
diff -u experiments/E266-four-two-roof-release-composition/evidence.json \
  local/experiments/E266/composition.json
```

## Late release result

The pinned room map confirms open columns at X960 and X976 and the
right wall at X992. The ordinary fall reaches the pipe-height check
after 28 updates. Every late release has positive raw speed equal to
its cached speed and fits the X959.4375 bound. The tighter cut retains
the E122 control release and reproduces the right-wall bounds X820.5
and X823.

The follow-up finishes both late cohorts in **5,452,130** advances.
It admits 13,027 of 182,731 releases on 7631 and 7,639 of 116,115 on
7632. Three clean 7631 branches reach right-pipe support. The strongest
reaches X937.75/Y128 at raw −24 on 7659 and ties the archived relaxed
return of X813.75 on 7710, **13/16 pixel short** of the mouth. No contact
branch reaches a comparable support and no 7632 branch survives to
right-pipe support after the cutoff.

Together the passes cover all 797,681 E131 releases at this grounded
starting phase. The newer clean path ties the position bound, so no
emulator replay or timing check is warranted within the defined test.
Other upstream force phases, fresh jumps and renewed roof departures
after relanding are outside the result.

```sh
python3 -B experiments/E266-four-two-roof-release-composition/compose.py late
diff -u experiments/E266-four-two-roof-release-composition/late-evidence.json \
  local/experiments/E266/late-composition.json
```
