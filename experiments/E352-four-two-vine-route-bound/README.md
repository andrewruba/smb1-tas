# E352 · Check the real 4-2 vine against the earlier World 8 boundary

E122 and E311 reach the World 8 pipe on 7711 and playable 8-1 on
7933. A correct latch by 7710 on the same loading path would move
playable 8-1 to 7912. E019 reaches the right room using the source
vine. E020 makes a persistent in-room displacement to X202 and
reaches playable 8-1 on 8605. The exploratory source vine sequence
waits extensively, so the observed delay alone does not bound a
fast route. Check whether a much earlier source vine could pay for
the mandatory alternate entrance with the shorter room approach.

## Fixed controls and optimistic route

Reuse the pinned original ROM and NTSC original-PPU FCEUX 2.8.0.
Replay these unmodified movies from power-on, preserving both input
ports and all FM2 commands. Observe the source vine's height,
auto-climb, area change, new room setup and first normal control.
Use the E020 control to confirm the stable warp-room displacement,
eventual World 8 latch and normal playable 8-1. The two fixed
replays end no later than 7900 and 8700, for a total budget of
16,600 movie advances. Keep raw logs under ignored
`local/experiments/E352/`.

| Movie | Starting state and comparison | SHA-256 |
| --- | --- | --- |
| [E019 high vine](../E019-code-inconsistencies/vine/candidates/facing3-high.fm2) | Original R000 start, then the documented early high contact to the correct warp room | `e28efff0e07b0362575287a1cff34e00df86562cf9f7a883a3ca2772a9fd5902` |
| [E020 teleport continuation](../E020-teleport-control/continuation/candidates/teleport-to-8-1.fm2) | Same source and arrival followed by the retained X202 placement and ordinary right-shaft return | `082ca1e62b13945ec53881975ea2eb73f91a8c2cb8f1fd968dd53d50b8b107fb` |

Bound the three successive portions from R000's playable 4-2 on
6584. On the underground approach grant X56 instead of X40,
instantaneous maximum running speed, unrestricted terrain travel,
and exact contact when the earliest head probe reaches the
X1024 vine block. Check the source's horizontal position writers
for an earlier stock contact. Overlap all aiming, vertical
positioning and travel after spawning the vine with its growth.
Grant immediate area change as soon as the first climbable tile
can be written. Check the source to see whether this tile can be
written before the usual first-vine growth gate.

Next, allow the fastest phase of the actual alternate entrance.
Account for initialization, the fresh entrance vine reaching its
required height, the movement gate and the rightward release.
Check whether any carried state, arrival-page choice or controller
override can change these stages in the same normal-vine path.
Where a gate cannot be bounded from the verified code, grant an
earlier transition and state the resulting scope. At room ready,
grant immediate stable X202 with full running speed and permit
instant reversal. Score the earliest normal eastern shaft route
through the roof lip, allowing any earlier grounded or airborne
approach consistent with that passage. Check the loaded E025
terrain, the player probes and any usable stock position writer.
Do not charge the E020 teleport setup, staircase climbs, braking
or time spent falling if those costs can overlap the horizontal
motion. A new left-side roof penetration or a different entrance
mechanism is outside this comparison.

If the optimistic finish can reach the mouth by 7710, isolate its
required source spawn and room arrival timing before defining a
separate changed-input family. A real qualifying controller route
requires the correct World 8 latch, actual playable 8-1 and the
calibrated original-start axe measurement.

## Results

Both original-start FCEUX replays matched the archived events. The
high-vine controller spawns the source vine on 7039, starts the
automatic climb on 7497 and changes area on 7543. The warp-room
entrance starts at **X56/Y240 on 7569** with a fresh height-zero
vine. Height 96 arrives on 7760, Y152 on 7860 and normal control
on 7885. The other replay moves from X57.75 to **X202.75 on 7895**,
keeps that X on 7896 and grounds on 7914. It latches the correct
World 8 pipe on **8390** and starts playable 8-1 on **8605**, 672
frames after R000.

An optimistic calculation puts the same entrance and east-shaft
return on **7729 at the earliest**, 19 updates after the required
7710 latch.

| Segment | Favorable timing assumption |
| --- | --- |
| 4-2 ready to source spawn | Grant X56 at full running speed on 6584. Aim directly for the X1024 vine block with the X+8 head probe. Even granting free passage through terrain, X1016 takes 384 updates, through 6968. |
| Source spawn to area change | Overlap all travel and positioning with growth. The first climbing write needs height 32. The best phase reaches it in 61 elapsed updates if growth can start on the spawn update. Give the source auto-climb and any additional tile height free. |
| Warp-room normal vine entrance | Charge 26 elapsed updates for the fixed screen and entrance setup, including the mandatory initialization lag. Give the height-96 gate the best growth phase, 189 updates instead of the observed 191. The forced Up moves at most 7/8 pixel per update apart from rounding, so the 88-pixel climb needs 100 updates. The stock small-Mario rightward exit takes another 25, for a total of 340. |
| Room start to World 8 mouth | Start on X203, beyond the verified placement, with immediate full pace. The E025 roof ends at X959. The left foot at X+3 first clears it on X957. Grant 302 eastward and 58 westward updates at 2.5 pixels per update to the mouth's eastmost X812.9375. Grant an instantaneous turn and no extra vertical cost. |

The source's 4-2 lifts carry vertically. Ordinary side corrections
cannot add a pixel in the same direction as full-speed movement.
The destination is ground-area pointer 47 at entrance page 0.
`InitializeArea` clears the frame counter, motion, vine objects
and timers. `Entrance_GameTimerSetup` creates a new entrance vine
because the source's forced Up survives in `JoypadOverride`.
`DisplayIntermediate` skips the lives wait for alternate mode 2.
The remaining source path uses one area setup, 22 screen updates
including all 12 column sets, one secondary setup and one entrance
setup. The initialization adds the measured mandatory lag update.
That gives 26 elapsed updates before the entrance vine exists.
`VineEntr` then gates movement on height 96 and supplies Up or
Right itself. The readiness check requires X at least 72.
In the pinned small-Mario entrance, the first Right sends X56
to X71 and sets `ClimbSideTimer` to 24. The subsequent trace holds
X71 until the next permitted side switch, when Mario advances to
X75 and gets normal control. `ClimbSideTimer` at `$0789` decrements
in the frame-timer range on each active update, regardless of
where the interval timer stands. This yields 25 updates from Y152
with the stock side-switch state. The calculation allows two fewer
updates than the measured 342-frame entrance for a favorable
vine-growth phase. Up to 18 more updates of allowance anywhere
would still leave this route at or after 7711.

This test covers the ordinary source spawn, small-Mario vine
entrance and ordinary pass outside the east roof lip. A different
entrance state or an actual passage through the west roof seam
would need separate evidence. No new input branch met the
qualifying condition. [Compact evidence](evidence.json) ·
[Result rows](results.csv)

## Reproduction

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 -B \
  experiments/E019-code-inconsistencies/verification/trace.py \
  --movie experiments/E019-code-inconsistencies/vine/candidates/facing3-high.fm2 \
  --out local/experiments/E352/high-001 --start 6970 --end 7900
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 -B \
  experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E020-teleport-control/continuation/candidates/teleport-to-8-1.fm2 \
  --out local/experiments/E352/teleport-001 --start 7885 --end 8700
python3 -B experiments/E352-four-two-vine-route-bound/report.py \
  | diff -u experiments/E352-four-two-vine-route-bound/evidence.json -
```
