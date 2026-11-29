# E273 · Keep westward pace on the 1-2 middle-pipe return

R000 enters the World 4 pipe on 3766 and starts playable 4-1 on 3981.
The earlier interval requires the correct pipe by 3758, with the
right edge of the two-tile mouth at X2860.9375. E191's closest
grounded turnaround occurs on 3722 at X2939.9375/Y128 with raw −2 and
the correct warp already active. Its measured 3758 Down attempt is
X2903.3125/Y103 with raw −24. This experiment measures whether an
opposite-facing short hop can retain more westward speed and land
before the deadline. The potential local change is smaller than the gap
to the earlier World 4 mouth.

## Fixed input comparison

Use the exact E191 `closest-grounded-return.fm2` through 3722. The
original-start trace and exact full-RAM branch are pinned. In stock dry
movement, grounded Right changes facing while existing leftward speed
can survive. A fresh A with Left can then apply doubled horizontal
friction with the opposite facing retained in air. The early landing
can also restore the grounded running cap. Compare that mechanism
against the inherited return under the same camera and warp state.

From 3723 through 3757 use Left+B, except on the update before launch
use either Right+B or Left+Right+B. Launch on 3734 or 3735 and keep A
with Left+B for one or two updates. Use Down alone on 3758. These are
eight edits plus the unchanged and restoration controls. No controller
2 or command changes are permitted. Measure complete RAM through 3758,
including facing, movement, X, Y, speed, camera and effective Down.
Replay the strongest actual result from power-on in pinned FCEUX.
Only a correct earlier mouth qualifies for a separate 4-1 split and
full-run replay. Keep bulk observations in `local/experiments/E273/`.
