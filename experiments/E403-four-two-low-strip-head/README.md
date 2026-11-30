# E403 · Check the unobserved low head contacts at the second 4-2 strip

R000 is the parent. The best verified World 8 pipe is on 7711.
The target is an intended 47/0 source latch by 7160, World 8
by 7710 and playable 8-1 by 7912. Verify the original-start
displayed axe before claiming a run saving. The second-strip
checkpoint is X911.625 at raw speed +40 with 132 integer
camera pixels on 6982.

E399's lowest observed underside contact is Y133. The stock
head branch can also act at Y126, Y127 and Y132. A contact
at Y126 or Y127 can send the same update to the deep foot
branch and leave more time to renew a hold after the bump.
The loose pace bound in E399 grants such an early sample
without ordering the preceding side collision. Check the
actual geometry before and after these unobserved contacts.

## Bounded comparison

1. Reuse the pinned E130 6921 start at X810.5625/Y176, raw
   +40 and camera X698, the E399 changed original-start
   controls and the loaded E382/E399 tiles. Check the
   small-player `HeadChk`, `DoFootCheck`, `DoPlayerSideCheck`,
   `BumpBlock`, `ImpedePlayerMove` and `ScrollHandler` order.
   The temporary `$23` block keeps the same player foot and
   side response in the scoped geometry. Check affected
   strip columns X864–911. Keep independent facing and
   moving direction whenever raw speed is zero.
2. Screen all three dry classes and A held 1–35 from E399's
   fresh launch dates 6922–6944. Keep first low head samples
   on 6940–6960. At the first rising sample at or below
   Y141, grant all X in the necessary backwards range up to
   the root's full-speed cap, the least unimpeded camera,
   and any stock raw speed. Check that no prior strip probe
   could have established a hold on this straight
   first-jump approach. Allow signed speed changes of at
   most two units per update before the head, keep both
   feet before sides after it, and apply only an admissible
   correction. A preceding higher head ends this rising
   path. Include runs with earlier side corrections. Merge
   identical live states, and report any excluded terrain
   or incomplete cohort. End before a second fresh jump.
   Allow 12 million relaxed movement checks and 175,000
   states per layer. If necessary, check the earliest and
   lowest dates first, and report the rest as incomplete.
3. Apply E399's favorable post-head continuation until
   Y136 or the last useful reset date. For a low head, grant
   both vertical response speeds zero and +1, retaining its
   fraction and fall class. Include the foot or side reset
   the same update. Retain one context for each joint
   6982 projection. Use at most eight million subsequent
   movement and 250,000 scalar checks, and 150,000 retained
   continuation states. No output from a granted phase is
   treated as a playable movie.
4. A jointly qualifying low head earns up to four explicit
   physical launch groups from the E130 movie. Compare
   no more than 384 changed native controller timelines
   and 36,000 advances through 6982, retaining both ports,
   simultaneous directions and original commands outside
   the controller 1 edits. Independently pin a representative
   original-start witness and any live joint bridge pass.
   A verified bridge earns a correctly loaded source-pipe
   and World 8 timing test. Keep bulk outcomes under
   ignored `local/experiments/E403/`.

## First tranche and remaining intervals

The first comparison reaches its 12-million-move limit during
the 106th interval. The 105 completed intervals grant zero low
head states. The interrupted profile is a 6928 standing-class
launch with 13 A updates. Its current sample is 6937. Keep that
interval in the follow-up because it did not finish.

Use the same pinned controls, exact dry vertical profiles,
ordered head, foot and side rules, and deterministic interval
ordering. Verify the first receipt and resume at interval 106
of 392. Use a separate 52-million-move allowance, the same
175,000-state layer limit, and the original post-head and
conditional emulator budgets. Preserve the two receipts. Do
not repeat the 105 completed intervals or treat the cut interval
as covered. A second movement cap leaves the remaining interval
count explicit. [First receipt](evidence-first.json)

## Geometric completion plan

The second positional pass adds 133 completed intervals and
reaches its 52-million-move limit during the 6940 running
launch with ten A updates. Across both passes, 238 completed
intervals grant zero low head states. [Second receipt](evidence-second.json)

For the full interval list, encode the sixteenth-pixel positions
as bitsets indexed by signed speed and remembered direction.
Camera and timer affect the eventual score. Within the loaded
strip, the first head and side probes depend on position, speed
and remembered direction. Omit camera and timer for this screen.
Use the same starting X grants, signed speed limits, first-head
exclusions and side-reset order. Stop head paths at their first
bump. Permit 1.5 million position-mask transitions and four
million terrain-mask checks. Check that the new screen agrees
on all 238 previously completed intervals. If it admits a lower
head, restore camera and timer for those intervals and apply the
original post-head check under a separate 12-million-move pre-head
allowance. Record incomplete intervals and retain the earlier
receipts.

## Result

The position masks complete **all 392 intervals** from the
2,415 dated dry jump profiles. They check 723,344 position
transitions and 5,760 terrain probes. No state reaches a first
head contact at Y126, Y127 or Y132. This agrees with both
camera-aware tranches across their 238 completed intervals.

The completed scope uses the straight first jump from E130's
6921 floor start, including any earlier side corrections in
that jump. A second jump or actor interaction remains outside
the checked scope. No low head state qualified for recovery or
native playback. The best verified World 8 entry remains 7711.

[Geometric receipt](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E403-four-two-low-strip-head/low_head.py \
  | diff -u experiments/E403-four-two-low-strip-head/evidence-first.json -
python3 -B experiments/E403-four-two-low-strip-head/low_head.py --remaining \
  | diff -u experiments/E403-four-two-low-strip-head/evidence-second.json -
python3 -B experiments/E403-four-two-low-strip-head/complete.py \
  | diff -u experiments/E403-four-two-low-strip-head/evidence.json -
```
