# E407 · Check the earliest zero-signature roof positions in 4-2

E311 takes the World 8 pipe on 7711 and starts playable 8-1 on
7933. A correct pipe latch on 7710 can start playable 8-1 on 7912.
This comparison screens earlier roof setups for that gate in the
original single-player NES game.

## Starting positions and controls

E401 and E402 verify full-speed Y32 support on 7546 at X757.0625,
facing east and west respectively. E404 verifies a one-sixteenth
brake that moves both facings to X757.0 on the same frame. All four
roots have raw and cached speed 40, eastward movement, side mask
255, a zero running timer, zero vertical speed and move
force, stored Y fraction 56 and fall force 144. E342's fall profile
places Y fraction 56 in the zero-signature class. The completed
phase comparisons at those two positions reach none of E364's 56
early release states.

E025's loaded roof and E371's stock foot test give X756 as the
westernmost normal Y32 support. Use the authenticated E400 cap
line through 7546 to bound the slower continuations of that approach
at X757.0625. Compare every sixteenth in the inclusive interval,
18 positions total. At each position keep both pinned motion tuples
and vary the horizontal force across the 64 residues from 0 to 252
in steps of four. This yields 2,304 starting states. The two measured
positions account for 256 controller-backed states from E401, E402
and E404. Grant the other 2,048 states for the comparison. The cap
line bounds the retained approach and its slower variants, leaving
other earlier arrival paths outside the calculation.

| Controls | X on 7546 | Measured force east / west |
| --- | ---: | ---: |
| [E401](../E401-four-two-early-roof-force-phases/evidence.json) and [E402](../E402-four-two-left-facing-zero-roof/evidence.json) | 757.0625 | 140 / 164 |
| [E404](../E404-four-two-shifted-west-roof-support/evidence.json) | 757.0 | 196 / 20 |

## Bounded comparison

1. Check the original-start movie and trace receipts for the four
   measured poses. Recheck the full movement tuples, vertical
   signature, support threshold and cap line against the stock
   movement and loaded terrain used by E371, E401 and E404. Check
   the measured positions in their four isolated phase comparisons
   against the archived E401, E402 and E404 counts. Keep those
   controls separate from the additional positional grants.
2. Reproduce all 56 E364 exact zero-signature release states on
   7630 under the existing 18-million-update backward fall cap.
   Seed the [E397 position bitsets](../E397-four-two-archived-roof-roots/roots.py)
   with the full union on 7546. Keep the exact stock position,
   raw speed, force, cached speed, facing, movement direction and
   running fields. Use the same necessary backward X/raw-speed
   masks, west support threshold and favorable eventual World 8
   warp lock. Preserve both simultaneous direction pairs. Follow
   continuous ordinary roof steering from 7547 to the first east
   fall, with the gate test at 7630. Use at most 30 million
   represented forward advances for all four control passes and
   35 million for the union, with 225,000 exact states in any layer
   and 120 seconds across the forward comparisons. Record the
   furthest completed date and the reason for any interruption.
3. If the union reaches a release, trace the winning paths back
   through the exact bitsets to identify qualifying 7546 positions,
   facings and force residues. Allow up to 8 million represented
   predecessor checks and 45 seconds for this step. Report the
   joint root tuples and at least one recovered steering target if
   available. Mark incomplete predecessor coverage separately.
   Treat a surviving grant as a target for separate earlier-input
   reachability work. Any later movie would need to establish that
   root with controller inputs, reach warp control 6 and camera
   X770 before release, and verify the actual 7710 latch, playable
   8-1 and the calibrated displayed axe in original-start playback.
   This arithmetic pass uses existing local traces and runs no
   changed movies. Store bulk evidence in `local/experiments/E407/`.

The bound covers the dated full-speed zero-signature supports and
continuous ground steering through their first ordinary fall.
Other dates, earlier arrival paths, slower raw speed on 7546,
the fraction-248 fall signature and fresh roof jumps are separate.

## Completed comparisons

The four pinned controls reproduce the archived movement counts and
reconfirm the cap line from X62.0625 on 7268 through X757.0625 on
7546. The backward check reproduces all 56 zero-signature gates.
The necessary position and raw-speed screen admits 1,024 of the
2,304 starting states, including all 256 controller-backed states
and 768 of the positional grants.

| Comparison | Represented moves | Peak states | Exact release matches |
| --- | ---: | ---: | ---: |
| E401 east at X757.0625 | 7,213,949 | 22,093 | 0 |
| E402 west at X757.0625 | 7,201,936 | 22,093 | 0 |
| E404 east at X757.0 | 5,907,142 | 17,972 | 0 |
| E404 west at X757.0 | 5,898,180 | 17,972 | 0 |
| All 18 positions and both facings | 7,287,486 | 22,093 | 0 |

All five passes complete through 7630. An independent pass through
the original E397 solver gives the same union counts. The full
position envelope produces no earlier controller target. The
verified World 8 latch remains 7711, with playable 8-1 on 7933.

[Evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E407-four-two-earliest-zero-roof-position-envelope/positions.py \
  | diff -u experiments/E407-four-two-earliest-zero-roof-position-envelope/evidence.json -
```
