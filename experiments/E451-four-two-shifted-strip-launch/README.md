# E451 · Shift the starting fraction before the second 4-2 strip

R000 is the full-run reference. Start with E130's pinned
[thin-strip movie](../E130-four-two-shelf-descent/candidates/earlier-thin-strip.fm2).
It reaches the frame-6921 lower floor at X810.5625/Y176,
raw speed 40, camera X698 and force 72. The earlier deep-foot
route reaches X876.75 with camera X745 on the last held update,
four sixteenths short of 132. It already has enough X and speed
at the frame-6982 bridge. A bridge pass needs X911.625, raw 40
and a 132-pixel gap. The later gates are the correct 47/0 source
by 7160, the World 8 pipe by 7710, playable 8-1 by 7912 and a
verified earlier displayed axe.

E438 covers every force at the stock X810.5625 starting position.
Test whether moving the floor position one or two sixteenths west
opens a slightly better deep-foot fraction or camera column at
the first reset. `LRAir` and `ImposeFriction` let an airborne Left
update subtract 228 from the force before motion and reduce
the integer raw speed by one if that subtraction borrows. The next
Right recovers the running cap. The position difference survives
ordinary capped movement, while either direction can still change
force before a later collision. `ScrollHandler` and `DoFootCheck`
use integer position and can react differently at a column boundary.
Compare these measured position changes separately from force changes.

## Bounded comparison

1. Use authenticated E130/E215 observations from 6886 through
   6982. At 6886 Mario is X723.0625/Y107 at raw 40, with camera
   X611. Change Right to Left on exactly one airborne row from
   6887–6894, or on two of 6887–6891 separated by at least two
   updates. Preserve A and B. In either case test zero, one, three
   or eight later B-only coast rows from the end of 6914–6921,
   preserving the original A bit. Limit the lower-floor comparison
   to 56 changed histories and 9,100 native advances. Require the
   unchanged restored control to match all archived observations.
2. Keep the strongest one-, two- or three-sixteenth shifted
   X6921 floors, at raw and cached speed 40, with the exact stock
   vertical state, 112-pixel camera gap and no side response. Choose
   up to eight distinct measured position and force states. Use
   E419's stock ordered model for a 6924 A11 jump and westward
   first deep reset at Y118 on 6940. Carry each distinct exact
   contact on cameras X744–746 under the verified E419 motion and
   collision order. Compare against the stock force-72 control
   and deduplicate identical exact contacts within this experiment.
   Allow up to six million model checks, 160,000 states per layer
   and 90 seconds, and report incomplete coverage separately.
3. Replay up to three stronger or tied held-camera projections
   by restoring actual controller prefixes and inheriting E130
   after the last held update. Verify the new first-foot and final
   hold in native playback through 6982. Allow up to 9,000 native
   advances in this batch. Pin a new live gain from power-on in
   FCEUX. If actual position, speed, and gap meet the bridge
   thresholds, check the established fast shore, vine and source
   continuation through the actual intended destination. Keep all
   original commands and controller 2 and keep bulk evidence in
   ignored `local/experiments/E451/`.
