# E354 · Match a running-class 4-2 roof reland to the pipe return

E122 and E311 latch the World 8 pipe on 7711 and reach playable 8-1
on 7933. An equivalent latch by 7710 can reach playable 8-1 on 7912.
An actual playable split and the calibrated displayed axe from the
original start are required to establish a run gain.

E345's ordinary grounded runs find no exact release that can reach
the World 8 pipe in time. E350 compares a fresh jump that stays
airborne at the roof edge. E348 bounds later ordinary run-offs with
retained fall force 96 or 112. A fresh running-class hop that first
relands at Y32 keeps fall force 144. Its airborne friction holds
facing fixed and its landing may change the vertical position
fraction. These effects could reach a different horizontal state
before the ordinary first departure.

## Bounded comparison

1. Use the pinned E122 movie through lock on 7596, X882.0625/Y32,
   raw and cached +40, camera X770 and warp control 6. Validate the
   stock ground and both E315 hop controls with E350. Compare the
   64 distinct cap-preserving E132 horizontal lock phases after the
   pinned E122 state if the remaining budget permits. A new jump
   initializes the vertical fraction, so an equal E162 lock motion
   already covered by these phases needs no separate trial.
2. Reproduce E345's exact backward fall states for force 144 and
   representative fractions 0 and 248 on 7630–31. E342 verifies that
   all 256 fraction bytes share one of these two collision profiles.
   Use the full stored signature for each modeled reland fraction.
   Confirm the qualifying release state counts and the E345
   position, speed and facing gates before matching a hop. Allow
   the existing E345 backward limit of 18 million updates per
   cohort and report any interruption.
3. Compare a single launch with cached speed at least 25, followed
   by the first normal reland at Y32 before the ordinary release.
   Compare held A from one through 32 updates, sharing identical
   horizontal trajectories across holds. The shortest running jump
   takes 21 updates to reland, so launching after 7610 leaves no
   ground update before the final 7631 release. Check verified
   `PlayerPhysicsSub`, `LandPlyr`, `FallingSub` and the roof tiles.
   Use all distinct grounded input classes and all four horizontal
   masks in air. Exclude earlier run-offs, a second grounded jump,
   and a route beyond the independently bounded east wall. Use
   exact movement phases and ordinary collision order. Use relaxed
   backward X and raw-speed reachability as a necessary condition.
   Retain exact X where it is needed to match release states or
   export a witness. A farthest-X relaxation may rule out a phase
   if the full matched release stays east of that upper bound.
   Limit movement to 42 million exact advances and 220,000 states
   per layer for the hop and ground comparison. Record clearly
   which lock phases, launch dates, and relands finish.
4. A reachable qualifying release earns up to 16 native continuations
   with the matched fall path, the known E122 return and independent
   Down pulses through 7710. Verify both controller ports and movie
   commands. Pin any earlier World 8 latch from the original start
   in FCEUX, verify the playable split and the displayed axe, and
   preserve no more than two distinct verified diagnostic movies.
   Use only ordinary controller inputs. Keep full traces and trial
   movies under ignored `local/experiments/E354/`.

## Result

The backward fall check reproduces all 1,000 release states from
E345 with a favorable 7710 return. There are 56 on frame 7630 for
the fraction-zero profile, 416 on 7630 for the fraction-248 profile
and 528 on 7631 for the fraction-248 profile. All require facing 3
and the running speed flag. The pinned E315 control confirms that
the first downward roof-height sample relands when a foot still
overlaps the roof.

The search completes all 14 launch dates 7597–7610 from both the
pinned E122 state and the remaining 63 lock phases archived in
E132. It retains exact X and the horizontal state in ground and
air, keeping one controller history per reachable state. Collision
profiles group equal reland states with the same vertical fraction
behavior on the later run-off. Timer zero in the air is equivalent
for horizontal friction, and the timer expires on the shortest
possible reland in any case.

| Starting states | Exact movement checks | Peak layer | Relands in profile 0 | Relands in profile 248 | Matched releases |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pinned E122 | 8,254,166 | 83,589 | 55,735 | 38,402 | 0 |
| Other 63 E132 lock phases | 18,152,681 | 125,486 | 78,607 | 54,722 | 0 |

No qualifying release earned a further gameplay replay. The result
covers one running-class hop and normal roof reland at the measured
lock position. Different lock positions or collision geometry remain
outside the comparison.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
mkdir -p local/experiments/E354
python3 -B experiments/E354-four-two-running-roof-reland/reland.py screen \
  > local/experiments/E354/screen.json
python3 -B experiments/E354-four-two-running-roof-reland/reland.py report \
  | diff -u experiments/E354-four-two-running-roof-reland/evidence.json -
```
