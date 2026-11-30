# E422 · Check an injury-held 4-2 source descent

E311 enters the 47/0 source pipe on 7161, starts playable warp-room
control on 7236, enters the World 8 pipe on 7711 and starts playable
8-1 on 7933. E299 pins the ordinary World 8 loading cadence. E260
actually enters the source pipe one update earlier, but its saved
scroll opens the later 66/8 destination during descent. Check whether
a timed powered injury could hold that camera long enough to retain
47/0 with ordinary NES controller inputs.

## Starting condition and timing hypothesis

E260's early remake latch on 7160 is X1348.0625/Y128 at camera
X1216, with saved scroll +1, change-area timer 48, side timer zero,
master timer zero and destination 47/0. On 7161 the camera advances
to X1217. On 7162 it reaches X1218 and destination changes to 66/8.
E395 finds the same destination loss on its earlier archived latches.

In verified PRG0, `HandlePipeEntry` at `$DEE8` can write engine 3
and the fixed 48-update descent when Down and both feet qualify.
`PlayerInjuryBlink` at `$B245` first calls the background-capable
controller routine when the master timer falls from the injury's
255 to 239. E053 identifies that call as hit plus 16 updates and
the shrink flag suppresses ordinary movement until much later.
Taking a vertical pipe during that call could replace the injury
engine before it clears the master timer. If the latch retains a
live side hold and master timer at least 49, the NMI timer branch
at `$80F6` would keep the side timer live for the whole descent.
`VerticalPipeEntry` still calls `ScrollHandler` and independently
decrements the change-area timer at `$B20B`. A camera already at
X1216 or earlier could therefore preserve 47/0 despite saved +1.

This requires a powered hit by 7144 for a latch by 7160. An initial
projection from E222's E218 cap line, X1340.8125 on 7152, grants
free power and full +2.5 movement on every update from hit plus 16.
That reaches at most X1323.3125 by 7160. The faster E136 approach
pins X1310.5 and camera X1198 on 7121. It has more forward pace
and needs a separate bound on how it could gain separation while
bringing the camera no farther than X1216.

## Bounded source and archive comparison

1. Verify the injury, shrink, background foot and scroll code in
   the stock PRG0 listing. Check actor collision parity, current
   engine, powered status, offscreen tests, pre-motion actor boxes
   and Mario's applicable size boxes. Confirm the hit update's
   ordering relative to movement and the fixed 16-update delay
   before the first possible Down latch. Verify the grounded
   source X1348–1356 foot geometry and the nearby Piranha plant's
   actual box. Check the side timer during the shrink calls, the
   48 independent pipe decrements, the interval timer freeze and
   the area reset. Use E053's injury source audit and E260's
   original-start early and standard latches as timing controls.
2. Authenticate the highest relevant timed pace and camera rows
   already retained by E260, E384 and E395. If needed, read the
   relevant pinned E128, E320, E311 and E136 controls and the E136
   far-strip archives for earlier projected arrivals. Keep the
   movie, frame, X/Y, camera, side timer, player status, direction,
   enemy slot and destination from the same row. Allow at most
   16 named trace files, 200 MiB of trace data and 60,000 selected
   rows. Use only observations actually covered by each trace.
   Count later-only observations separately. An earlier bound can
   project forward from a preceding measured anchor and its stock
   movement limit. A later observation alone supplies no earlier
   position bound.
3. For the present route, bound each plausible powered hit through
   7144, the earliest background Down call, the camera at that
   call, and the farthest achievable X by 7160. Grant power and
   post-delay movement where they favor the necessary screen.
   Confirm the player cannot move horizontally during the initial
   delay on the checked track. Check any contact, active platform
   scroll or other position writer before relying on the ordinary
   cap. Keep the E136 fast and wide-camera cases separate from
   E218's cap line. Require a joint X, camera and actor geometry
   at the same date rather than combining their independent best
   values. Allow 200,000 geometry or movement calculations. Record
   unknown powered preparations, incomplete intervals and genuinely
   different movement writers separately from excluded histories.
4. A concrete eligible powered setup with a recoverable controller
   prefix earns up to two changed original-start pinned FCEUX
   replays through 7245, within 14,500 total updates. Change only
   the specified controller 1 rows and preserve simultaneous
   direction pairs, controller 2 and movie commands. Confirm actual
   collision and injury, then Down, side hold, scroll, master timer,
   destination and intended room control. Carry at most one
   qualifying witness through the calibrated displayed axe in
   pinned original-start FCEUX, capped at 18,500 updates. Audit
   the interval and lives-screen timers along the continuation.
   Injury can leave the interval clock at a different phase, so
   compare actual playable 8-1 to 7933 and the displayed finish
   to R000. Keep bulk artifacts under `local/experiments/E422/`.

This check concerns the retained dry source approaches and nearby
stock actors. An unobserved earlier powered route or a different
horizontal position writer remains a separate prerequisite.

## Results

The source timing check confirms that the first background-capable
controller call comes 16 updates after a hit, so the latest useful
hit is **7144**. The size animation prevents ordinary movement until
hit plus 52 at the earliest. Even granting every animation phase,
there are at most three ordinary movement updates before scheduled
cleanup. Standing Super Mario's collision box is wider than Small
Mario's. The two normal pipe-foot probes keep the same horizontal
offsets after the size change.

The pipe countdown and the side timer use different update paths.
A master timer of 49 at a successful latch would preserve the
side timer across all 48 descent updates. The pinned E260 early
entry reaches 47/0 on 7160 with both timers zero. It reaches
camera X1217 on 7161 and changes to 66/8 on 7162. The unchanged
control uses all 48 descent updates and reaches playable warp-room
control on 7236.

The archive check authenticates 12 receipts. Among the **12,936**
live hit-window rows scored, none is powered and none reaches a
possible standing collision with the source Piranha while in the
required window. The farthest X with camera at most X1216 and
destination 47/0 is **X1328.9375**. It appears in both E136
far-strip batches, with one observed sample on 7136 and another
on 7143. The size animation admits zero ordinary movement updates
before 7160 from either date. The separate Piranha-bearing E128
route actually enters the small-player death routine on 7155 at
X1343.875/Y128, camera X1212, eleven updates after the hit deadline.

From the E218 cap line, even granting full-speed movement from the
first control call reaches only **X1323.3125** by 7160, **24.6875
pixels short**. E136's earlier X1310.5/camera X1198 pose on 7121
has additional pace. Staying unheld at the ordinary camera gap
keeps it below X1329 while camera X1216 is still safe. Even granting
an immediate one-pixel east correction at the prior brick strip
on 7122 and the fastest dry restart from there reaches at most
X1340.375 by 7144. The comparison allows X1340.5 as the earliest
mouth approach with three free running updates at the end of the
size animation. This last bound covers a return correction at
that strip and grants the most favorable timing for those moves.

The conditional descent mechanism has no timed controller setup
in the retained routes. The scan grants ordinary movement and
checks actual actor, position and camera fields together. An
earlier powered prefix, a geometry change during the shrink, or
another source of motion would need separate evidence. No new
movie qualifies for replay. The verified World 8 latch stays 7711.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E422-four-two-injury-held-source-descent/observe.py \
  | diff -u experiments/E422-four-two-injury-held-source-descent/evidence.json -
```
