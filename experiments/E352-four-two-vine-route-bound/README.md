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
```
