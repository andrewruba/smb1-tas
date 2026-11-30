# E433 · Extend the first-strip walking input by one update in 4-2

This experiment uses ordinary controller inputs in the original
single-player NES Super Mario Bros. and read-only game observations.
R000 is the full-run reference. The local comparator is E183's
pinned [extended walking hold](../E183-four-two-early-upper-side/candidates/extended-walking-hold.fm2).
Score a position improvement as small as one sixteenth at the same
movie frame with at least 132 integer pixels from the left camera
edge. The earlier source-route bridge target is X911.625/raw40 with
that separation on 6982. E311's correct source latch is on 7161,
its World 8 pipe is on 7711 and playable 8-1 begins on 7933.

## Starting state and prediction

The E183 movie SHA-256 is
`0962b7a7d8d9747c5fc81310e47f93d136639fe55bb9ae01f71692bf42a9c5a3`.
Its archived original-start FCEUX trace is
`local/experiments/E183/fceux-deep-001/trace.csv` with SHA-256
`4ec1afd823d2cedffa141e698f0be438f6bc558e6a3de9de294cebab416cf045`.
The trace uses the verified NTSC ROM and FCEUX 2.8.0 in
`toolchain.json`. E183 holds Left+Right+B on 6942–6945. After
6945 Mario is grounded at X809.1875/Y112, raw and cached speed 21,
horizontal force 192, facing 3, moving right, camera X680 and side
timer 3. E183's walking recovery compared the four-row pulses on
6942–6945 and 6946–6949; neither extends the first pulse to five.

Change player one's row **6946** from Right+B (`R.....B.`) to
Left+Right+B (`RL....B.`), keep Right+B on 6947 and keep the
ordinary one-update Right+B+A jump on 6952. In verified stock
`X_Physics`, the added Left delays the facing change by one
update. The predicted 6946 raw speed is still 23, while the force
is 96 and facing stays 3. Then 6947 Right+B uses 456 friction
units with the mismatched facing and movement directions before
returning to normal 228-unit running updates. Check the stock
walking and running cap selection, friction and carry order, and
compare the actual support and scroll.

| Movie frame | Pinned E183 | Changed-row projection |
| --- | --- | --- |
| 6947, final held update | X812.125/Y112, raw 24, force 108, camera X680, timer 1 | X812.1875/Y112, raw 25, force 40, camera X680, timer 1 |
| 6982, bridge checkpoint | X891.0625/Y112, raw 40, force 152, camera X759, timer 0 | X891.875/Y112, raw 40, force 84, camera X759, timer 0 |

The projection gives +1/16 at the final held update and +13/16
at the bridge. Integer camera separation is 132 at both
checkpoints. The 6952 jump remains in the running vertical class,
and the projected second-strip support is Y112 on 6972 as in
E183. Native playback decides both predictions.

## Bounded comparison

1. Authenticate the E183 movie and compare its archived trace
   against a fresh original-start FCEUX replay. Export one changed
   controller history with only player one's 6946 field changed.
   Preserve the command, player two, all other movie rows, and both
   simultaneous direction pairs. Use the existing read-only FCEUX
   observer instead of a general harness for this fixed two-movie
   comparison. Replay both from the original start and collect
   frames 6944–6982 under ignored `local/experiments/E433/`.
2. Confirm the pre-edit RAM and score each positive X difference
   in sixteenths where the live state has 132 integer separation.
   Bank a bridge gain if 6982 has a positive X lead at that gap and
   raw 40. Compare the measured jump and 6972 support. Record any
   collision, contact or camera mismatch alongside the result.
3. If an actual qualifying lead reaches 6982, replay both unchanged
   suffixes through 7054 for one paired carry comparison. Observe
   second-strip run-off, platform contact and the first live Y176
   far-shore support. Compare X, raw speed, camera and contact dates
   at identical movie frames. Stop this comparison at 7054, or
   score the last live common checkpoint if an ordinary fall or
   different destination prevents a comparable shore arrival. Keep
   the bridge result independently of that carry outcome.
4. A bridge pass at X911.625/raw40/gap132 earns a separate
   continuation for the correct 47/0 latch by 7160, World 8 pipe
   by 7710, playable 8-1 by 7912 and the calibrated displayed axe.
   Otherwise score the local force and position gain in sixteenths
   without a section-time or finish saving. Keep one selected FM2,
   compact JSON evidence and the experiment-template results CSV.

The planned native budget is one changed history and at most four
original-start observer runs through frame 7054, including controls.
