# E421 · Check the last possible first roof landings in 4-2

E311 latches the World 8 pipe on 7711 and starts playable 8-1
on 7933. A correct latch on 7710 can catch playable 8-1 on 7912.
E417 excludes ordinary grounded continuations from the granted
first roof poses through 7569. A longer final jump from the upper
staircase can postpone the first Y32 support at almost full pace.
Check its ordinary no-jump continuation with the same exact return
targets in stock single-player Super Mario Bros.

## Physical deadline

Use the E400 cap line of X757.0625 on 7546 plus 2.5 pixels per
update, E025's loaded stair and roof tiles, E310/E402's pinned
running stair controls, and the pinned small-Mario geometry used
by E411 and E417. Start in the intended warp room at the verified
entry timing. Use the original PRG0 movement and read-only local
observations. The comparison assumes no earlier roof support
and a first ordinary east fall after the new support. Renewed
roof jumps, alternative room arrival, and actor movement are
outside this comparison.

1. Reproduce E417's 25 distinct release date/X/raw triples behind
   the 56 zero-signature targets on 7630 and the 416 and 528
   fraction-248 targets on 7630 and 7631. Reconstruct the
   maximum possible remaining displacement from each date and
   signed raw speed with a backward scalar recurrence independent
   of E397's position instrument. Give up to two raw speed units
   of change, the ground drop to walking cap and the near-idle
   resets. Verify the compulsory late braking and maximum spare
   allowances of seven and 24 raw position units before applying
   them to the staircase. Also compare to a relaxed route with
   every compatible ground or airborne horizontal transition
   until the compulsory braking tail. Audit the earlier cap line
   and the actual movement and sign checks around a collision.
2. Test the stock side rule against the amount of spare pace.
   A west correction spends at least 16 raw position units and
   an east correction spends at least 24, because it needs
   nonpositive raw speed. Either correction resets speed, so the
   following update spends at least 38 more units. Apply this to
   recent staircase corrections. Verify that the ordinary Y32
   landing corridor is clear of side tiles and the first rise
   cannot bypass the right side through a coin, head response,
   collision gate or already admitted position inside the wall.
   Charge raw 27 or less at takeoff and the two subsequent
   relaxed recovery updates, as in E417. Check all three dry
   jump classes and include an actual maximum continuous A hold.
   Verify the latest possible first descending Y32–36 sample
   and the earliest first roof X756 against the same cap line.

   | Last support | First player X with right-side obstruction | Expected latest launch | Longest running arc to the roof | Expected latest support |
   | --- | ---: | ---: | ---: | ---: |
   | Y48 | 755 | 7545 | 53 updates | 7597 |
   | Y64 | 739 | 7539 | 49 updates | 7587 |
   | Y80 | 723 | 7532 | 45 updates | 7576 |
   | Y96 | 707 | 7526 | 41 updates | 7566 |
   | Y112 | 691 | 7520 | 36 updates | 7555 |

   From Y48 the first rising update reaches Y43. Its right side
   probe at Y67 still finds the first roof tile if player X is
   at least 755. Even giving up 24 raw units, the cap line on
   7546 puts Mario at X755.5625 or farther east. Check the same
   first-rise sample for the lower treads. The full running jump
   rises 82.5 pixels in 32 updates. The first eight falling
   updates recover 15.75 pixels. The remaining descent from the
   Y48 starting height takes 13 updates to sample Y33. Give all
   earlier western platforms their verified rightmost takeoff
   positions and full speed. In the remaining older map west of
   X512, even a Y0 takeoff must fall short of X756. Check that
   Y128 or deeper never rises into the ordinary roof landing band
   and a no-jump departure or a stock head response adds no late
   near-cap first support. Budget 25,000 stock vertical/geometry
   advances and five million signed-speed relation checks. If
   the first-rise side exclusion is unverified but the grounded
   side stop still proves the upper date of 7598, include 7598.
   If either the deadline or pace proof fails, report the
   remaining horizon explicitly and keep the tested subset partial.

## Exact no-jump comparison

1. Screen the new first roof dates 7570 through the audited
   physical deadline. Grant all four-aligned force residues, both
   plausible facings, rightward motion, the stock cache, and the
   two dry fall signatures. Verify the running fields and timer
   against the E411/E417 dry-horizon argument at these dates.
   Keep alternate fields if the proof cannot exclude them.
   Apply the independently checked signed-speed position masks
   and the weaker one-update speed-loss bound used in E417. Verify
   the four-update loss separately and retain its counts. If the
   independent and existing masks disagree, retain the union with
   the generous interval projection and record the difference.
2. Use E397's lossless position bitsets and E414/E417 dated seed
   insertion through the first ordinary roof departure. Reproduce
   the E417 boundary-date eligibility counts as a control. Retain
   every possible later root inside the safe masks. Deduplicate
   identical dated position, motion and fall signature within the
   comparison. Preserve simultaneous Left+Right and Up+Down.
   Keep the known E345 backward fall limits of 18 million checks
   per target cohort. Allow one million admitted origins per
   signature, 25 million represented moves for zero and 75
   million for 248, and 300,000 states and 120 seconds per
   signature. Record tested dates and any unfinished layer.
3. A match earns up to eight million predecessor checks and
   45 seconds per signature to recover the exact first support
   and necessary subsequent inputs. A granted pose still needs
   an actual staircase history. Use the pinned E310 or E400
   controller history and only dates and last holds admitted by
   the recovered position, speed and phase. Allow at most 128
   native staircase variants and 25,000 native advances total,
   then up to four candidate continuations through 7935. Preserve
   both direction pairs, controller 2 and every FM2 command.
   Verify actual camera X770 and warp control 6, correct World 8
   entry by 7710, playable 8-1 and calibrated displayed axe from
   the original start in pinned FCEUX. Keep bulk observations
   under `local/experiments/E421/`.

## Result

The backward speed and position checks reproduce the 7569
boundary and all 1,000 exact release targets. Across **841,620**
signed-speed checks, the independent and existing masks agree.
The maximum spare pace is seven raw position units for the zero
signature and 24 for the 248 signature. The retained E025 side
probe on 7548 shows the one-pixel correction and speed reset,
and the next update still has raw speed zero.

The latest admissible first roof support is **7597**. The
staircase audit checks all 99 held-A profiles and grants 153
hypothetical rising head contacts. It takes 8,638 vertical
updates and 134 geometry checks. The first-rise exclusion holds
at all five treads. Y112 can sample Y36 after 37 updates, one
later than the estimated first crossing above. The latest
Y112 roof sample is therefore 7556, which leaves the overall
deadline unchanged. The maximum Y48 arc and cap-compatible
launch date give a theoretical deadline. They remain allowances
in the exact comparison.

| Fall signature | Dates with admitted roots | Granted origins | Ground movement advances | Peak layer | Last frame | Matches |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Zero | 7570–7597 | 96,768 | 5,221,041 | 24,235 | 7630 | 0 |
| 248 | 7570–7597 | 555,520 | 30,290,296 | 146,919 | 7631 | 0 |

Both comparisons finish within every limit. No root earns a
controller recovery trial. The verified World 8 latch stays
7711 and playable 8-1 stays 7933. This result covers first dry,
near-cap roof supports on the verified room entry and ordinary
ground steering to the first east fall.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
mkdir -p local/experiments/E421
python3 -B experiments/E421-four-two-late-first-roof-support/late_support.py \
  > local/experiments/E421/comparison.json
python3 -B experiments/E421-four-two-late-first-roof-support/late_support.py --report \
  | diff -u experiments/E421-four-two-late-first-roof-support/evidence.json -
```
