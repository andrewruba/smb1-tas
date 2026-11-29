# E280 · Check extra jump and ceiling contacts at the 8-4 raised pipe

R000 enters the raised pipe on 16184 and starts playable fish-room
control on 16354. The best earlier Down input stops at X2435.9375 on
16183, one sixteenth short of the mouth. Seek actual pipe entry by
16183. An earlier playable start must carry through the calibrated
displayed axe before it counts as a full-run saving.

## Starting states and hypothesis

E155 tests the ordinary Y96 wall footing with A held one through six
updates, then grounded steering with no fresh A after pipe-top support.
An extended A hold could end its rise against the ceiling and change
the later descent. An extra A edge could use an earlier actual Y64
support to change horizontal acceleration with a different input
filter on Down. Compare both for a timely descending foot check.

Use the original-start pinned E129 three-update arc through 16163 at
its Y96 wall support and the E119 fast-early-support movie through
16173 at X2421.5625/Y64, raw +13. The E025 room-two columns show a
continuous ceiling at Y32 and raised-pipe top at Y96. Small Mario's
head adds 18 and each foot adds 32 to his Y. The ceiling can stop a
rising player no earlier than Y29. `HeadChk` sets vertical speed to
1 on a solid ceiling and leaves the fractional position intact.
`LandPlyr` requires a nonnegative vertical speed and a Y64–68 sample
to reach the pipe routine from above. The existing E155 model already
matches the normal walljump and grounded updates against pinned RAM.

## Fixed gameplay and vertical comparison

- From E129, press fresh A on 16164 and hold for 7–20 updates. Keep
  the original horizontal and B inputs until the deadline. On 16183
  use either Down alone or Right+B+Down, keeping A if the hold is
  still active. This is 28 changed histories.
- From E119, use a second fresh A on 16174–16177, holding for 1, 3,
  or 6 updates. Use Right+B on the approach and after launch, either
  directly or with Left+B on the update before launch when that
  update is available. Try both Down choices on 16183. This is at
  most 48 changed histories.

Use Down alone on 16184–16186 in both arms, keeping the exact earlier
movie, second controller, reset commands and other inputs. Run the V2
harness to 16186 with a direct and restored control per arm. Record
first A support, height, vertical speed, effective Down and actual
engine-3 pipe entry. A real earlier latch earns a separate fish-room
and full-run timing check. Independently replay the closest new
descending pose from power-on in pinned FCEUX.

Use exact eight-bit vertical fractions to compare all first-release
times in scope. From Y96 allow holds of at least seven on a fresh
16164 jump. From the earliest measured Y64 support, grant all three
ordinary launch profiles and any A hold up to the deadline. Verify the
fraction and ceiling treatment against the native vertical traces
before using it to rule on landing height. The calculation leaves new
earlier supports and enemy or other vertical position changes open.
Keep bulk evidence in `local/experiments/E280/`.
