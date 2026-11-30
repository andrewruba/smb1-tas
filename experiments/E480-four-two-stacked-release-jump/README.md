# E480 · Shift the first jump after the 4-2 stacked-brick camera release

R000 is the full-run reference. The intended source needs
destination 47/0 by 7160, World 8 by 7710, and playable 8-1 by
7912. Any earlier playable 8-1 needs original-start calibrated
displayed-axe verification.

E461 retains X812.75/Y112 on the last held frame 6938, with
camera X681, raw 24, force 140, and facing 3. It is 4/16 pixel
short of the 132-pixel separation. It uses Right+B on release
and the inherited one-update A jump on 6944. E461 changes up
to two direction/B rows on 6935–6941 with this jump fixed.
E337's fresh hop is on or before the last held update.

Ground steering can set left facing at positive raw speed.
A fresh grounded A then enters the airborne routine before
ground steering can face right again. At cached speed 25
or greater, the doubled running adder may reach cap earlier
than the existing f6944 jump. A different jump height can
also change the next brick contact. Keep the last held pose
fixed and check whether either effect retains useful X or
creates another real east correction after release.

## Bounds

1. Authenticate the pinned E461 power-on run on 6938–6995.
   Watch X, signed raw speed, force, facing, camera, timer
   and vertical state. At release, the source scroll test
   gives the full positive integer X movement to the camera
   at saved relative X at least 112 and side timer zero.
   Check the actual integer scroll on the first released
   update. Score any later gain in camera gap only with
   live game state and an observed physical contact.
2. Branch after 6938. Replace the original 6944 A with
   one launch on 6939–6947, held for 1, 2, 4, or 6 updates.
   For each launch allow the preceding row to use Right+B,
   Left, Left+B, Left+Right+B, or B alone, within the editable
   window. Also test two-row Left+B or two-row Left+Right+B
   before an A1 or A2 launch on 6941–6946, and a no-jump
   comparison. Use Right+B on the other rows of this window
   and inherit the movie thereafter. Keep up to 200 distinct
   changed histories through 6995 in at most 19,000 native
   advances. Compare at full speed on the bridge 6982 and
   check the first lift overlap.
3. Continue at most eight leading bridge histories with
   distinct real lift states through 7055. Prefer gap 132
   with pace, then live, fast lift states that improve X
   or retain a useful fractional phase. Use at most 9,000
   additional native advances and up to two pinned FCEUX
   power-on confirmations. Continue a genuinely pace-eligible
   gap-132 shore to the intended source and World 8. Keep
   both FM2 ports, command bytes and opposing directions.
   Store bulk observations under ignored local/experiments/E480.
