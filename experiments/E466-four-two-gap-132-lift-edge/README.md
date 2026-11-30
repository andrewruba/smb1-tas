# E466 — Carry the 4-2 walking camera gap through the lift

Parent record is R000. The start is E436's pinned six-coasts earlier-jump
movie, which extends E433's walking clip. It has X812.4375 and camera left
680 on 6947, X894.4375 at full running speed on 6982, and the true
`floor(Mario X) - camera left = 132` throughout the bridge. The E436
movie runs off the second strip on 6988, lands on the moving lift on 7002,
and jumps from it on 7012. It is 17.1875 pixels behind the ordinary source
pace on 6982.

## Trial definition

1. Check whether the one-update hold of Left used by E461 can carry
   increased acceleration here. E436 already has raw X speed 23 before
   the 6947 release, so another Left+Right update might select the walk
   cap at 24 before it can double the next running adder. Screen all
   effective grounded direction, Up, Down, and B inputs without A on
   6945–6950 from the exact pinned 6944 state. Keep positive movement,
   the 6947 integer X812 on the held camera, and cached running speed
   at least 25 for the inherited one-update A launch on 6951. Rank
   by dry X when horizontal speed has reached the cap on 6964, then
   fewer controller edits. Verify the E436 movements against the
   checked-in horizontal model before calculating any bound. Limit
   the model to 100,000 distinct motion tuples on any date and at most
   1,000,000 transitions. Replay the fixed E461-style extra Left on
   6947 and at most one higher-X dry leader in pinned FCEUX. Recalculate
   the actual camera gap, second-strip support, and X lead on replay.
2. Screen three one-update A taps on the running second-strip edge from
   the unchanged E436 setup. Try 6986, 6987, or 6988, all after 6982
   at raw speed 40. Release the inherited A on 7012–7048 for these
   three movies and otherwise keep the suffix, including the 7064 hop.
   The native top test requires vertical box depth 0–5 and nonnegative
   vertical speed. Test whether the running tap changes the lift support
   geometry and yields earlier dry shore support without reducing X or
   the gap. No changes to the E433 or E436 movies.

Maximum five new power-on movies, through frame 7063, using pinned FCEUX.
Keep detailed outputs local and retain a small measured result and at
most one FM2 that establishes a useful real state. The observation
horizon measures position, lift support, the first far-shore support, and
camera separation. An earlier section start would require subsequent
source, interval, and axe verification.

## Measured result

The dry model reproduced all 20 archived E436 motion updates over
6945–6964. Through 13,500 ordinary controller transitions, the inherited
schedule reached the largest X on 6964 under the held X812 condition and
fixed jump. Keeping Left on 6947 capped raw speed at 24 instead of 25.
The controller replay measured a 4/16-pixel loss at 6982 and at 7054.
It kept gap 132 and the same moving-lift support on 7002–7011.

| Second-strip A tap | First far-shore support | Moving-lift support | X and camera pace |
|---|---|---|---|
| E436, no tap | Still airborne on 7054 | 7002–7011 | X1074.4375 on 7054, gap 132 |
| 6986 | No support through 7063 | None | Raw speed stops at the shore wall on 7023 |
| **6987** | **7023, X996.9375, Y176** | None | **Raw 40 and gap 132 through 7063** |
| 6988 | 7024, X999.4375, Y176 | None | Raw 40 and gap 132 through 7063 |

The two later taps use the running jump to cross the gap in one move.
The 6986 tap descends to Y177 at X994.4375 on 7022 and hits the left face
of the far shore on 7023. When the tap starts on 6987, Mario crosses
that face from above and is supported at X996.9375 on 7023. The movie
stays at X1074.4375 on 7054 and reaches X1096.9375 at Y176 on 7063.
The earliest landing preserves the E436 horizontal route to 7054.
It provides dry shore support 32 or more updates before E436, which
is still airborne on 7054. The absolute X on 6982 remains 17.1875
pixels from ordinary source pace.

The retained `candidates/edge-tap-6987.fm2` puts Right+B+A on 6987 and
Right+B on 7012–7048. The four power-on traces and their movie and trace
hashes are recorded in `evidence.json`. The new movie measures a shore
setup. Section start and full-run timing remain unverified.

Run `python3 -B experiments/E466-four-two-gap-132-lift-edge/edge.py`
to reproduce the FCEUX checks in `local/experiments/E466`. The
`--plan` option calculates the dry bound and exports local movies.
