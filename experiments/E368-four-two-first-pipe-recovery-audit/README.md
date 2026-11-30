# E368 · Verify the two 4-2 first-pipe recovery scores

The verified World 8 latch is 7711 and playable 8-1 starts on 7933.
A comparable latch on 7710 can reach playable 8-1 on 7912. This is
a read-only check of existing local original Super Mario Bros.
game traces and movement arithmetic. It runs no new controller
movies and makes no new timing claim.

E345’s exact fall comparison scores the first pipe-height position
with E131’s two-raw-unit westward acceleration bound. E342’s
relaxed return also grants an instantaneous positive-speed reset
and at least one westward pixel per update. The two functions can
disagree for a slow arrival. Check whether any retained arrival
changes qualification, and whether the stock terrain supplies a
mechanism to realize the additional movement.

## Bounded comparison

1. Verify the pinned E345 `facing-three-return.fm2` witness and its
   original-start receipt. Compute both return scores for its first
   right-pipe support on 7659 at X937.75/Y128 and raw speed −24.
   Preserve their comparison to the X812.9375 mouth limit on 7710.
2. Read only the existing `trace.csv` files under local E025, E118,
   E122, E145, E162, E197, E310, E313, E315, E330, E337, E338 and
   E345. Consider retained episodes whose first height crossing is
   observed between consecutive updates on 7626–7665, in the
   active World 4 warp room with warp control 6. Compare a maximum
   of 80 files, 250,000 trace rows, 256 MiB and 600 first crossings.
   Include only files smaller than 80,000,000 bytes. Report how many
   observations change score or qualify only under the broader score.
   These counts refer to archived observations, which can include
   the same controller history in multiple traces.
3. Use the hashed E025 columns and pinned E122/E162 fall traces to
   confirm the two force-144 vertical schedules, small-Mario foot and
   side offsets, the distinct roof and pipe samples, and the E336 east
   wall bound. In each fall profile, derive an east-to-west position
   floor at the last blocked roof sample. Use the raw 24 westward air
   cap after reversal and at most two raw speed units per update to
   bound first-pipe-height X for a nonnegative terminal speed and for
   terminal speed at least −13. Check the earliest possible pipe side
   contact after a slow westward landing. Allow up to 4,096 bounded
   vertical and velocity arithmetic steps and a 160-update horizon
   per profile. Record the margin against the 7710 mouth.
4. Keep the scope to the two stock no-jump fall profiles. Fresh hop
   comparisons E350 and E356 already used E342’s wider terminal
   score. Use only the retained traces, verified map and original
   game routines. Keep full local inputs outside the tracked report.

## Result

The original-start E345 witness lands on the right pipe at
X937.75/Y128 on 7659 with raw speed −24. Both scorers reach only
X813.75 on 7710, **13/16 pixel east** of the World 8 mouth limit.
The broader score gives no additional movement at this speed.

The trace check reads 55,109 rows from 70 retained files. It scores
387 first crossings in 33 files. Nine scores change and zero new
observations qualify. The closest changed case is grounded raw −13
at X955.875/Y128 on 7655. Its score improves from X828.9375 to
X828.875, still 15.9375 pixels short.

For both dry profiles, a first ordinary fall that stays airborne
must reach at least X957 before the invalid-foot band. A deep foot
can shift west by at most one pixel. In the Y48–55 roof-side band,
westward air speed caps at raw −24 and a left-side collision adds
an eastward pixel. Each blocked update loses at most half a pixel
west. This yields X953 at the last blocked sample for fraction 248
and X952 for fraction zero. The next 19 updates have clear probes
through first pipe height, west of the separately bounded east wall.

| Retained vertical fraction | Earliest first pipe height | Least first-height X at speed ≥ 0 | X on 7710 with the wider score |
| --- | ---: | ---: | ---: |
| 248 | 7654 | 934.25 | 814.5 |
| 0 | 7655 | 933.25 | 816 |

A negative terminal speed can change the score only at raw −13
through −1. Backward speed limits put these arrivals at or east
of X925.75, so they cannot bypass the right pipe on its west.
The eastern bypass at X957 or farther east also misses, even with
instant raw −40. For a right-pipe landing, it takes at least four
updates to leave west of X916 at full cap and six more to fall to
Y136, where the side probe can touch the pipe. The normal score
already grants a full westward pixel from update eight onward.
Eastward departure also leaves the pipe on the wrong side for a
westward correction. The 1,669 arithmetic steps therefore close
the scoring difference for these two stock fall profiles.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E368-four-two-first-pipe-recovery-audit/audit.py \
  | diff -u experiments/E368-four-two-first-pipe-recovery-audit/evidence.json -
```
