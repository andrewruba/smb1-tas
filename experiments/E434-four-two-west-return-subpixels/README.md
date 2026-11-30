# E434 · Bank subpixels on the verified 4-2 westward pipe return

E122 and E311 enter the World 8 pipe on 7711 and start
playable 8-1 on 7933. A correct latch on 7710 can reach playable
8-1 on 7912 at the same loading phase. R000's calibrated
displayed axe is 17,868. First measure small, repeatable
position gains on the westward return. Score lower X at equal
date, camera and playable route, in sixteenths of a pixel.

## Pinned comparison starts

Use E122 `world-eight-7711.fm2` and E311
`remake-from-r000.fm2`, with their pinned original-start FCEUX
traces. E122 reaches X937.75/Y128, raw −24, force 0 and facing 3
on 7659. It reaches X815.1875/Y125, raw −40 and camera X770
on 7710, then Down enters World 8 on 7711. E311 starts the same
landing with force 52 and reaches X815.3125 on 7710. E131's
pinned first-ranked descent reaches the same landing with force
32, but its experiment ends before the return.

`X_Physics`, `ImposeFriction` and `OnGroundStateSub` allow an
airborne capped Left input to shift the fractional force without
changing the horizontal step. Removing Left while retaining B
on 7657–7659 is predicted to change E311's force from 52 to 20
without changing the landing coordinates. The inherited ground
turn and airborne climb may keep the resulting 1/8-pixel west
lead through 7710. E131 and E345 prioritized the 7710 mouth
threshold. This pass also scores actual smaller changes against
the pinned E122 and E311 position traces.

## Bounded gameplay comparison

1. Authenticate E122, E311 and E131's pinned original-start
   reports and the stock PRG0 hash. Verify the difference between
   grounded and airborne friction in the local disassembly.
   Compare one E311 variant with B only on 7657–7659 using
   restored and direct controls. Use E122 from 7620 for a separate
   native V2 batch. On one update from 7621 through 7669 replace
   the horizontal and B bits with each distinct combination,
   preserving A and all other buttons. Run through 7712. Limit
   the two batches together to 350 changed controller histories
   and 53,000 native advances. Preserve controller 2, all FM2
   commands and opposing directions exactly. Compare restored
   control RAM to the matching pinned trace over their common
   frames. Score X at the landing, regained running cap, 7688
   and 7710 separately. Require camera X770, warp control 6,
   live play and a correct World 8 latch by 7711 for a banked
   final approach. Record weaker transient gains independently.
2. If an early change gains westward progress or better force
   by 7659 and a later single-row change re-accelerates sooner,
   compare up to 24 combinations from the actual same parent,
   with at most 11,000 further advances. Otherwise use that
   budget on retiming the ground preparation by one update
   on 7660–7663, and one fixed E131 comparison that inherits
   E122's return after its observed 7659 landing. Keep the
   inherited A timing except for a fresh launch shifted with
   its corresponding ground preparation. Compare every result
   against the same boundary and retain the best measured tape.
3. Pin at most two useful local gains from the original start
   through 7940, within 16,000 FCEUX advances. Compare native
   and pinned RAM through their common frames and verify that
   the correct playable 8-1 timing is preserved. A changed tape
   that reaches the actual mouth X812.9375 or farther west by
   7710 earns a separate early Down trial and displayed-axe
   verification. A pixel gain alone is reported as local
   improvement. Keep bulk data under ignored `local/experiments/E434/`.
