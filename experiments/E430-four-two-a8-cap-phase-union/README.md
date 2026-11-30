# E430 · Compare seven A8 roof coasts across three frame-7579 holds

E311 enters the World 8 pipe on 7711 and starts playable 8-1 on
7933. A correct latch on 7710 can catch playable 8-1 on 7912.
E429 verifies one full-speed left-facing A8 reland on 7578.
Its frame-7579 A31 jump overlaps all earlier descent states
that it reaches. Seven other horizontal forces can reach the
same cap position outside the older launch layer. Compare them
together with Small Mario's ordinary stock controller inputs
in the original single-player NES Super Mario Bros.

## Fixed controller preparations

Use E429's pinned `left-a8-coast.fm2` as the native control.
Its E402 history reaches X757.0625/Y32 on 7546, raw and cached
speed 40, leftward facing, rightward motion and force 164. All
variants inherit Right+B+A on 7547–7554. Keep Right+B after the
hold until the table's first B-only update, then coast with B
through 7578. Preserve original controller 2 input and every
FM2 command and keep both opposing direction pairs available
for the second jump.

| Terminal coast length | First B-only update | Expected force on 7578 |
| ---: | ---: | ---: |
| 9 | 7570 | 156 |
| 10 | 7569 | 212 |
| 12 | 7567 | 68 |
| 13 | 7566 | 124 |
| 14 | 7565 | 180 |
| 15 | 7564 | 236 |
| 17 | 7562 | 92 |

The left-facing capped Right update adds 200 to force modulo
256. Coasting holds force and raw speed. Every variant is
expected to reland on 7578 at **X837.0625/Y32**, raw and cached
speed 40, zero running timer and stored Y fraction 48. At this
exact X the E374 west-facing first A1 jump on 7558 supplies the
odd force class from seed 44 with 21 available updates. Its
remainder orbit misses these seven high phases. The other old
cap-timed west-facing flights finish in the even force class,
and a final cap-preserving ground Left gives force at most 44.
Recheck the older maximum for each measured force. E429 covers
the eight-update coast, force 100, as the authenticated control.

## Bounded native and descent comparisons

1. Authenticate E429's selected movie and original-start trace,
   E402's 7546 state, the loaded E025 roof and pinned PRG0.
   Use one native batch of the seven fixed coast variants,
   retaining direct and restored controls. Branch at 7546 and
   stop at 7578 under 8,000 native advances. Verify the changed
   controller rows and full RAM agreement between the native
   base case and pinned E429 through all 33 observations.
   Check each variant's complete motion, dry flight, first
   supported position and unchanged vertical state across
   the shared horizon. Record any measured discrepancy and
   which of the seven poses are eligible for comparison.
2. Compare the **7579 A30–A32** cells in one horizontal
   frontier. Reconstruct the E356 and E374 exact sets once
   for the entire batch through the last gate, using
   E429's dated starts, same archived receipts, necessary X and
   signed raw-speed masks and collision profile. Allow eight
   million relaxed and backward checks, 24 million older exact
   movements, 150,000 states per layer and 120 seconds.
   A partial or unverified set earns no overlap subtraction
   by count alone.

   | A hold | Gate | Y / stored fraction | E356 states | Additional E374 states |
   | ---: | ---: | ---: | ---: | ---: |
   | 30 | 7634 | 35 / 104 | 2,004 | 20 |
   | 31 | 7634 | 32 / 128 | 2,004 | 20 |
   | 32 | 7635 | 33 / 64 | 1,000 | 4 |

   Require vertical speed 4 and move force zero at all three
   gates. Verify each vertical state and collision profile
   independently. E356's relaxed A32 route grants X957.4375
   and raw +4 on 7635, and projects X810.5625 on 7710. It
   gives a separate later deadline-compatible allowance.
3. Advance all admitted native phases in a single horizontal
   frontier. Use all distinct stock second-jump horizontal
   input effects and the same width and time caps. Subtract
   overlap only at identical X, complete horizontal motion,
   frame, vertical state and fall collision profile. Give
   the new comparison eight million represented moves. Score
   unmatched states through first right-pipe height using the
   verified E350 order and the required X812.9375 on 7710.
   Keep lower X granted from maxima distinct from actual
   native starting positions. Retain controller predecessors
   for a qualifying state, with at most eight million recovery
   checks and 45 seconds.
4. Replay an eligible timing contender's starting prefix in
   pinned FCEUX 2.8.0 from the original start, NTSC and original
   PPU. The force-236 prefix may also serve as a representative
   under the same settings. Limit the prefix checks to one
   qualifying and one representative movie, each with at most
   8,000 completed advances. Require native RAM agreement.
   A recovered contender earns at most four changed native
   continuations through 7935, each under 10,000 advances.
   Require real camera X770, warp control 6 and Down latch to
   World 8 by 7710. Confirm playable 8-1 on 7912 and the
   comparable calibrated displayed axe through pinned
   original-start replay before claiming a run gain. Keep
   bulk evidence in `local/experiments/E430/`.

The second-jump comparison covers the three stated holds.

## Verified coast preparations

One native batch completes all seven coast histories in 7,834
advances. Its E429 control matches all 33 pinned RAM samples.
Each changed history reaches the expected force at
**X837.0625/Y32 on 7578**, with raw and cached speed 40,
leftward facing, rightward motion, timer zero and stored Y
fraction 48. The [force-236 representative](candidates/coast-force-236.fm2)
matches all 33 native RAM samples from the original start in
pinned FCEUX. Its first Qt-minimal startup completes.

## Shared descent comparison

The older reconstruction uses 10,205,123 movement checks
and reproduces all six archived state counts for A30–A32.
Its maximum at identical launch motion is X837.0 for each of
the seven measured forces. All seven preparations advance
that maximum by 1/16 pixel.

| A hold | Gate | Y / stored fraction | Admitted states | Exact archived overlap | New descent states |
| ---: | ---: | --- | ---: | ---: | ---: |
| 30 | 7634 | 35 / 104 | 971 | 971 | 0 |
| 31 | 7634 | 32 / 128 | 971 | 971 | 0 |
| 32 | 7635 | 33 / 64 | 495 | 495 | 0 |

The shared frontier uses 30,114 new movement checks and
finishes within the limits. Every admitted descent state
matches old X, motion, vertical state and fall collision
profile. No return or timing trial qualifies. The verified
World 8 latch remains 7711 and playable 8-1 remains 7933.

[Evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E430-four-two-a8-cap-phase-union/coast_union.py observe
python3 -B experiments/E430-four-two-a8-cap-phase-union/coast_union.py pin
python3 -B experiments/E430-four-two-a8-cap-phase-union/coast_union.py compare \
  | diff -u experiments/E430-four-two-a8-cap-phase-union/evidence.json -
```
