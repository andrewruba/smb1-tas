# E366 · Steer independently into the upper 4-2 gap

E344 reproduced an eastward correction at X469.125/Y120 with camera
X357 on 6788. Its earliest resulting Y128 supports were on 6790.
E363 completed the exact shelf carry from the pinned correction and
three archived floor states, with no path meeting the pace and camera
gate. E344's approach into that correction used selected braking
patterns. Independent steering before the gap may give a different
first foot, an earlier side hold or a more useful temporary floor.

R000 is the parent. The first checkpoint is X564.125 at raw speed 40
with at least 132 integer camera pixels on 6843. A timing candidate
must actually latch the 47/0 source pipe by 7160, retain the intended
destination, enter the World 8 pipe by 7710 and reach playable 8-1
by 7912. Check the calibrated displayed axe from the original start.

## Starting state and bounded comparison

1. Use the original-start E128 `upper-shelf-run.fm2`, SHA-256
   `fa025e7518acd7217528d5b89d848c92e4a011c96124c54e623fd37b6cd3913d`,
   and its pinned local trace after 6775. The root is grounded at
   X445.5625/Y112, raw and cached speed 40, force 64, right facing
   and motion, camera X333, clear sides, running timer 10 and no
   camera hold. Verify that the unchanged route leaves the isolated
   shelf on 6782 and regains the opposite Y112 support on 6784.
   Check the E344 pinned east correction and archived early-floor
   rows using the same executable movement and collision order.
   Use `PlayerCtrlRoutine`, `ScrollHandler`, `DoFootCheck`,
   `DoPlayerSideCheck` and `ImpedePlayerMove` in the verified source.
2. Compare the first crossing approach from 6776 through 6796 with
   A released. Independently allow all meaningful dry grounded
   direction and B masks and all four airborne directions, retaining
   simultaneous directions. Track speed, force, facing, terrain,
   side bits, timer and camera. Use the actual loaded X448/Y144
   brick, the X464 gap and the X480 deep face. Record every viable
   first X480 deep-foot or side stop or held Y128 support and merge
   identical full states. Exclude routes that leave the modeled
   upper approach or pass the wall above it without a camera hold.
   Count mutable or unsupported tile contacts separately. Prune
   only when a permissive forward cap cannot reach the first foot
   or the 6843 pace. Allow at most eight million movement checks
   and 350,000 states per update. Record unfinished coverage if
   either limit is reached.
3. Compare new contact states against the E344 and E363 roots. Keep
   at most four genuinely distinct useful starts, favoring earlier
   holds, farther-east X at the same camera, and a lower camera at
   comparable pace. Reuse E363's exact shelf continuation and its
   per-root limits of 12 million updates and 450,000 states. Replay
   up to four actual pace-and-camera qualifiers through 6843 with
   the local native harness, at most 12,000 emulated advances. Pin
   the strongest qualifying movie independently from power-on in
   FCEUX. An actual 6843 pass earns a separately bounded correct
   source-pipe and World 8 timing trial. Preserve controller 2,
   movie commands and other controller 1 rows. Keep bulk data and
   unused exports under `local/experiments/E366/`.

## First-contact follow-up

The initial full comparison reached its layer ceiling on 6785
after 2,516,152 checks and before any observed X480 contact. That
arm is incomplete. The follow-up concentrates on the first crossing
that can make a new or improved contact by 6789, at most one update
later than E344's pinned inward foot. End a trajectory when it
settles normally on the east bank at Y112 and X468 or eastward.
Any later approach requiring a return west is outside this arm.

The unsupported gap begins at X461. Without A, the last ordinary
Y112 support sets raw vertical speed and movement force to zero.
Grant the whole fractional range and the fastest dry fall force
144. A first foot at Y117 or deeper needs at least five additional
vertical updates after leaving support. Thus a contact by 6789
needs the first unsupported sample by 6784. For every active
grounded approach, grant an immediate running cap and require
that it still be able to leave the shelf by that date. When Mario
is already airborne, verify the remaining height and X travel to
one of the eligible wall probe strips. Keep exact motion, contact
order and phase for all surviving inputs. This bound applies to
the early contact deadline and keeps the later first-contact
possibilities outside the follow-up result.

Use one additional eight-million-check tranche and the original
350,000-state limit. Record both arms' actual coverage. Retain the
same four continuation roots and native/start-of-run timing limits.

## Result

The movement calculation matches all 21 inherited E128 updates and
15 E344 updates through its early Y128 floor. The saved E344 and
E363 files provide 813 distinct previous contact and floor states.

| Comparison | Movement checks | Last coverage |
| --- | ---: | --- |
| Initial approach | 2,516,152 | Width limit on 6785, before a contact |
| Early first crossing | 3,113,463 | Width limit on 6787, with 16,409 contacts |
| First X480 reset with the tighter reach bound | 3,204,859 | Width limit on 6787, with 17,155 contacts |
| Earliest possible contact | 232,189 | Complete through 6787 |
| First X480 reset through the next update | 1,449,489 | Advance limit during 6788, with 105,985 contacts |

The tighter comparison hands off at the first X480 reset. It grants
maximum acceleration until that point. A prior east correction at
the isolated brick can move Mario to at most X462.9375. The bound
allows that position, a fresh zero-speed recovery, and a subsequent
first X480 sample. This covers the direct first crossing with A
released. Returning from normal Y112 support on the east bank is a
different approach.

The complete earliest-contact comparison finds 17,155 first contacts
on **6787**, all westward deep-foot responses. The farthest reaches
**X468.8125/Y117 at camera X357**. At camera X356 the bound is
X467.9375. The incomplete 6788 comparison adds a westward deep foot
at X468.9375/Y117 with camera X357, only 1/8 pixel farther east one
update later. It also observes a modeled westward side correction at
X466.9375/Y120 with camera X355, raw speed zero and cache 15.

All four selected early states complete their exact shelf comparisons
in **3,266,112** further checks without reaching the joint pace and
camera gate. No native replay qualifies. Coverage of 6788 and later
first contacts remains incomplete.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
mkdir -p local/experiments/E366
for stage in carry early first-reset earliest next-update; do
  output="$stage"
  if [ "$stage" = carry ]; then output=check; fi
  python3 -B experiments/E366-four-two-upper-gap-steering/upper.py "$stage" \
    > "local/experiments/E366/$output.json"
done
python3 -B experiments/E366-four-two-upper-gap-steering/upper.py report \
  | diff -u experiments/E366-four-two-upper-gap-steering/evidence.json -
```
