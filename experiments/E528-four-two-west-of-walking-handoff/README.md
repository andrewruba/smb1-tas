# E528 · Recover from the earlier walking foot at camera X679

R000 is the timing reference. E527's original-start 6930
state reaches X797.5/Y63 at camera X679 after seven eastward
corrections. The next two updates encounter the upper right
side and both push Mario west to X795.5. The required left-side
probe at X798 is outside the favorable 6931 movement bound.
A negative raw step can instead skip a west correction while
still clearing the Right collision bit. This may retain a
better phase for reaching the far side of the camera hold
on the lower brick.

## Bounds

1. Authenticate the original-start E527 diagnostic generated
   by its native batch. Check 6923–6938 and the loaded upper
   brick, lower floor and normal scroll. Read `DoPlayerSideCheck`,
   `ImpedePlayerMove`, `ImposeFriction`, and `ScrollHandler`.
   Distinguish a side-bit change from a real west correction
   and record the side timer independently. Start after the
   actual 6930 X797.5/Y63/raw0 state at camera X679.
2. Try all pairs of Left+B, Right+B, Left+Right+B and B alone
   on 6931–6932. Coast B-only after the pair until continuous
   Right+B resumes on 6933–6937, then run to 6982. Allow
   80 changed histories and 11,300 native advances. Require
   the restored parent to match its original-start trace.
   Measure the lower Y112 support, last held camera update
   and X at raw 40 on 6982. Preserve commands, both ports
   and simultaneous directions.
3. From up to two real leading lower-brick supports with
   camera X679 and X beyond the restored comparison, try
   fresh A1 or A2 immediately or after one supported update,
   with ordinary Right+B or a one-row grounded Left+B prep
   where available. Allow 12 changed histories and 8,000
   native advances. Pin one useful controller phase or camera
   gain from the original start. A raw-40 bridge at X911.625
   with 132 camera pixels earns an intended 47/0 source test by
   7160, World 8 pipe by 7710, playable 8-1 by 7912 and the
   calibrated displayed axe. Keep bulk receipts under ignored
   `local/experiments/E528/`.

Results pending.
