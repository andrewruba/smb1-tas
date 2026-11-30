# E464 · Reach the west-camera 4-2 side probe with a fractional step

R000 is the record reference. The latest correct source timing is
still 7161, with World 8 on 7711 and playable 8-1 on 7933. A
converting 4-2 brick route needs X911.625 at raw 40 and 132
integer camera pixels on 6982, an intended 47/0 source by 7160,
World 8 by 7710, playable 8-1 by 7912 and the calibrated
displayed axe from power-on.

E179 starts the first deep foot at X791.875 with camera X680
on 6914, then reaches X797.8125 by 6920. E458 varies inputs
after 6909 and only gets to X797.9375 before the left-side
probe on 6921. E329's direct zero-speed handoff could start
one sixteenth farther east, but it still falls two sixteenths
short before either side update. The first running foot might
use the remaining pre-ejection fraction from an earlier force
preparation. A positive two-sixteenth step could reach the
left probe, avoid the usual west correction and let the second
side update handle the next contact.

Brush order matters. ImpedePlayerMove declines a left-side
east correction at positive speed, while still clearing the
left direction bit. ImposeFriction can brake a positive
speed when the pressed direction is masked. Test both side
samples with the actual saved facing, speed and force. The
hypothesis concerns stock NES gameplay and ordinary controller
inputs.

## Bounds

1. Authenticate the E179 power-on control, the E329 terrain
   and vertical recurrence, and all 64 controller-reachable
   E218 force variants at 6896. The archive movies share
   X748.0625/Y112, raw 40 and camera X636. Compare all eight
   horizontal and B masks from 6897 to 6914, holding A on
   6898–6908. Reject precontact terrain other than ordinary
   6897 shelf support and the first deep foot on 6914. Keep
   first post-correction camera X680 and pre-correction X at
   least X792.8125. Prune only when capped movement cannot
   reach that minimum. Preserve distinct collision and force
   states. Allow up to two million exact advances and 120,000
   states per layer. Verify the opening against the observed
   E179 samples on 6909–6914.
2. Compare all eight horizontal and B masks through the six
   remaining deep feet and both side checks on 6921 and 6922.
   Keep valid and sign-incompatible probes distinct. Score
   X before and after each side, movement, and the timer.
   This uses the same model budget. Preserve actual controller
   recipes with each novel contact. Allow up to four original-
   start witness replays through 6982, including one control
   if necessary. Require an actual X680 left probe or an
   improvement over the E179 position at the first side
   before keeping a diagnostic.
3. If the exact opening admits a novel useful contact, replay
   up to four contact leaders with controlled restart choices.
   Use Right+B, a one-update delay, or four Left+Right+B
   updates from 6933 or 6934, and a single A on 6944 or 6946.
   At most 32 native controller schedules and 33,000 native
   advances through 6982. Record first Y112 support, the last
   held X, and bridge position and separation independently.
   A jointly qualifying bridge earns a source continuation.
   Preserve simultaneous directions, controller 2 and FM2
   commands. Keep bulk data in ignored local/experiments/E464.
