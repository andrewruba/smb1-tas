# E459 · Combine the earlier 4-2 lift with the late tall-pipe jump

R000 is the full-run reference. The best verified 4-2 source entry
is 7161, the World 8 pipe is 7711 and playable 8-1 starts on 7933.
A candidate needs a correct 47/0 source by 7160, World 8 by 7710,
playable 8-1 by 7912 and the calibrated displayed axe, verified
from power-on with pinned FCEUX.

Use [E455's 7101 jump](../E455-four-two-descending-source-phase/candidates/late-tall-pipe-clearance.fm2).
Left+B on 7100, 7101 and 7108 reaches X1234.9375/Y72 at raw 40
on 7109. One more sixteenth would enter the pipe's blocking
column one update early. E457 preserves X and camera but changes
horizontal force by 28 on 7044 with a one-row A release on 6975.
Combine the measured lift change and tall jump. A different force
can change the timing of the borrow during the three brake rows
or the approach to the source, even when the earlier cap motion
matches. X_Physics and LRAir let an ordinary capped airborne
coast alter force without altering the running step.

## Bounds

1. Authenticate the E455 and E457 original-start ROM, FCEUX
   and RAM evidence. Replay stock E455 and its one-row A5 variant
   through 7163, recording full RAM at the lift, shore, prepared
   7099 footing, 7109 side probe, 7110 crossing and source
   top. Confirm whether the phase difference is isolated to
   acceleration force on 7099.
2. Use both measured FM2 histories and up to ten cap-coast
   preparations per history from selected documented airborne
   cap rows between 7045 and 7098. Verify parity of X, Y,
   camera, actors and motion on 7099 before using a preparation.
   Compare exact ground and air horizontal steps from 7100 to
   7112 with the running 7101 jump. Keep the stock terrain and
   first right side probe, allowing Right+B, B or Left+B each
   update, with no more than four Left+B rows. Compare the
   strongest states within 8/16 pixel of the unbraked pace.
   Preserve equal-X force differences and keep a legal input
   history per state. Cap the comparison at 4,000,000 exact
   advances and 140,000 distinct states per layer. Replay up
   to twelve new leaders through the pipe clearance in native
   NES playback and match the pinned restored control.
3. Carry up to eight replayed leaders through the late jump held
   12, 13, 14, 18, 22, 23, 24, 25, 26 or 27 updates. Measure the
   first source contact and farthest top support at camera X1216
   or earlier through 7160. Include the inherited E455 hold and
   compare one-row retuning on 7148–7158 on up to four competitive
   descents. A true safe mouth earns Down on the first attainable
   frame and full continuation. A changed source contact or
   strong retained phase earns one pin from power-on. Allow at
   most 220 replay histories and 80,000 total native advances
   after the initial measurement. Keep bulk data under ignored
   local/experiments/E459 and preserve both ports and FM2 commands.
