# E275 · Test a local entry into the lower floor after 4-1’s last gap

R000 reaches playable 4-2 on 6584. E274 verifies a full flag shortcut
after a slow enemy-assisted entry into the lower floor at X3070.4375
on the far side of the last gap. The measured underfloor ending takes
253 updates from that foothold to the grab. Starting it around R000’s
far-side landing on 5209 leaves a conditional 78-update setup budget
before the 5914 timer-write cutoff. An actual correct 4-2 split and
calibrated displayed axe determine a time gain.

## Geometry and measured starts

Pin R000 and the original-start E025 terrain and movement trace.
The X3024 column separates the upper approach from the empty
X3040–3071 gap. The far floor starts at X3072 on both Y208 and Y224.
The small-player right foot reaches it at X3060. The right side probe
can react from X3059, but the opposite side probe only sees the floor
from X3070. The foot response at Y181–191 can push one pixel horizontally
and clear raw speed before the side probes. A Y192 edge catch is a
different result from reaching that X3070 interior side probe.

Compare two actor-free approaches. The stock high descent is already
at terminal fall speed when it crosses the gap. An ordinary step back
off the right lip starts at Y176 with no downward speed, providing
different timing through the invalid-foot band. Use the actual carry,
facing and fall phase in both emulator comparisons. The E239 bound on
a fresh jump from an already caught Y192 shelf applies to the same
floor geometry, so this experiment targets direct entry instead.

## Fixed controller comparison

1. Branch at post-5184 X3005.5625/Y93, raw +40. Use Right+B except for
   Left+B starting on 5185–5204 for 1–16 updates, then coast for 0, 3,
   or 6 updates before restoring Right+B. Keep A released. Through
   5245 measure the first Y192 footing, horizontal correction and
   farthest live lower position. This is at most 960 changed histories.
2. Branch at post-5209 X3068.0625/Y176, raw +40. Start with Left+B,
   Left+Right+B, Left+Right, or neutral on 5210, then hold Left+B
   through the westward departure. Run four fixed scouts through 5265
   and locate the first off-floor sample in the gap. For each guide
   that leaves, switch to Right+B from 12 updates before through 11
   after that sample. Independently coast for 0, 2, or 4 updates before
   switching, making at most 288 additional changed histories. Keep
   A released. Measure far-side depth and survival through 5294.

Preserve controller 2, movie commands, and other inputs outside the
stated range. Include unchanged and restored controls. Retain an
original-start pinned FCEUX replay for up to two new lower contacts.
Only a surviving interior foothold by the timing budget earns a
separate underfloor flag continuation. Keep exhaustive output under
ignored `local/experiments/E275/`.
