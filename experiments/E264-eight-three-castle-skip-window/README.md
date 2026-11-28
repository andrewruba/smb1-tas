# E264 — Measure the 8-3 timing budget for skipping the castle walk

R000 reaches playable 8-4 on 15223. The E054 audit places the previous
timer-write cutoff at 14929 if the observed load and timing phase hold.
E028's real 8-3 pole-base clip skips the flag slide at clock 243, then
walks to the castle and triggers three fireworks. E060 demonstrates an
ordinary jump from beneath the 1-1 ground that skips both the slide and
castle walk. That replay uses a revived Koopa earlier in the level and
has no Bullet Bill at the pole.

Pin the existing original-start E028 and adapted E060 observations.
Compare first engine 5, star tasks 2, 3 and 4, clock digits, and the
post-grab foot and side contacts. Use E028's measured countdown and
firework duration to calculate what would happen if a new 8-3 grab
could also start star task 2 on the next update. Compare the first and
last clock-243 opportunity with the E054 cutoff. State the assumptions
on timer phase, music and transition explicitly. These are timing
targets and geometry constraints for a future controller family.

Use E028's saved f14492 foothold and the two actual subsequent rising
samples to identify why this setup falls outside the overlap between
a flag attachment and the first forced Right update's foot obstruction.
Read only the measured state and verified game code. No new input trial
or emulator replay is part of this comparison. Keep compact evidence of
the gates with the experiment and leave original captures in local storage.
