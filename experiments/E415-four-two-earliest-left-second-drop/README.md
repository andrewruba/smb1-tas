# E415 · Check the immediate second jump after the early left-facing A4 hop

This experiment uses original single-player NES Super Mario Bros.,
ordinary controller inputs and read-only emulator observations.
E311 verifies the World 8 pipe latch on 7711 and playable 8-1 on
7933. A comparable latch on 7710 can catch playable 8-1 on 7912.
Any gain requires actual pipe, playable split and calibrated
displayed axe timing from the original start.

E402 pins X757.0625/Y32 on 7546 at raw and cached speed 40,
force 164, facing left and moving right. Four updates of A
starting on 7547 are predicted to give a normal Y32 reland on
7572 at X822.0625, raw 40, leftward facing, force 244 and stored
Y fraction 112. The immediate second jump can preserve that
facing. Right+B+A on 7573 and Left+B+A on 7574 are predicted to
reach X826.9375 at raw speed 38 and force 244. The reland and
second-jump motion remain predictions until replay.

On E374's E310 full-pace history the first ordinary left turn
that preserves raw 40 is available on 7552. Its shortest fresh
left-facing hop cannot reland by 7572. E410 starts earlier from
E402 and checks first running relands through an ordinary fall.
It does not carry them into a second jump. Some new takeoff
motions may join the checked E356/E374 movement states during
the next flight. Compare exact state overlap at the downward
gate before testing a drop as new.

## One measured controller witness

1. Authenticate E402's retained movie and pinned original-start
   full RAM through 7546, the pinned PRG0 and E025 loaded roof.
   Recheck E405/E406's movement controls, the running hold
   arithmetic and normal Y32 landing in the stock contact order.
2. Keep the E402 prefix through 7546. Use Right+B+A on
   7547–7550 and Right+B on 7551–7572. For the diagnostic
   second-jump sample use Right+B+A on 7573 followed by
   Left+B+A on 7574. Change only controller 1 on those defined
   rows. Preserve controller 2 and every FM2 command. Run one
   changed movie with the direct and restored native controls,
   at most 10,000 advances through 7574. Replay it from the
   original start in pinned FCEUX. Check the predicted support
   and second-jump motion including both fractions and sides.

## Three immediate second-jump cells

1. Reuse E402's 64 cap-preserving controller preparations through
   the fixed A4 hop. Confirm the same position, leftward facing,
   running cache and Y32 reland for each. Retain the real input
   preparation for each compatible arriving force. Limit these
   checks to 20,000 represented prefix and hop updates. The
   second jump resets the retained vertical fraction.
2. Consider only a second running takeoff on 7573 with the A
   holds and first downward dates below. Reproduce the E356
   geometric and raw-speed gates with its original relaxed
   necessary test. Reconstruct the corresponding E356 exact
   gate maxima and compare to its archived gate counts. E374's
   final receipt adds zero gate states in these three cells.
   Subtract coverage only where the old check admits the same
   X and complete motion on the same date and collision profile.
   A failed reproduction leaves the affected cell un-subtracted.
   Cap the relaxed and backward work at eight million checks
   and the old exact reconstruction at 18 million movement
   checks. Limit peak width to 150,000 and time to 120 seconds
   for each comparison.

   | Second A hold | First downward gate | E356 exact gates | New E374 gates |
   | --- | ---: | ---: | ---: |
   | 30 updates | 7628 | 0 | 0 |
   | 31 updates | 7628 | 0 | 0 |
   | 32 updates | 7629 | 316 | 0 |

3. Use E350's exact launch and air transitions for the admitted
   A4 relands, including both directions held together and all
   other stock choices available through the verified input
   filter. Keep complete X motion and stock feet-before-sides
   collision order. Grant lesser X only under an identical
   motion maximum and retain that distinction in the result.
   Score only unmatched downward states through the first
   right-pipe support or bypass using the verified 7710 mouth
   bound at X812.9375. Cap the new exact work at 15 million
   represented movements, 150,000 states per layer and 120
   seconds. Report completed cells and any interruption.
4. A projected qualifier earns at most eight million additional
   represented movements and 90 seconds to recover a real input
   path at its exact X. Run at most four native histories through
   7935, with up to 10,000 advances per distinct prefix replay.
   Verify actual warp control 6 at camera X770 before the drop,
   the World 8 pipe by 7710 and the earlier playable split.
   Check any successful movie from the original start in pinned
   FCEUX through the calibrated displayed axe. Keep bulk output
   under `local/experiments/E415/`.

The comparison fixes the A4 first hop and the immediate second
launch. Longer or shorter first holds, a later second launch and
other contact geometry remain separate.

## Pinned reland and second-jump movement

The A4 returns to normal Y32 support on 7572 at X822.0625,
raw and cached speed 40, force 244, facing left, moving right
and stored Y fraction 112. Right+B+A on 7573 starts the second
jump at X824.5625 and resets the vertical fraction to zero.
The air brake on 7574 reaches X826.9375/Y22 at raw 38 and
force 244 while still facing left. All 29 original-start FCEUX
RAM samples match native.

## Exact downward gate comparison

All 64 E402 button preparations preserve the pinned A4
reland after 19,520 prefix and hop checks. The first hop adds
80 to horizontal force modulo 256. The evidence maps each
reland force to its E402 input preparation.

The old E356 ground and air comparison reproduces the
archived gate counts in 5,969,844 movement checks. The E374
receipt independently confirms zero additional states in
these three cells. The new comparison takes 118,110 movement
checks with a peak of 830 states.

| Second A hold | First downward gate | Admitted from new roots | Identical to checked gate states | New drop states |
| --- | ---: | ---: | ---: | ---: |
| 30 updates | 7628 | 0 | 0 | 0 |
| 31 updates | 7628 | 0 | 0 | 0 |
| 32 updates | 7629 | 316 | 316 | 0 |

The measured early second-jump motion yields no additional
position and motion pair at the required downward gates. No
new drop qualifies for playback or timing. The verified World
8 latch stays 7711.

[Pinned movie](candidates/early-left-a4-relay.fm2) · [Evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E415-four-two-earliest-left-second-drop/second_drop.py compare \
  | diff -u experiments/E415-four-two-earliest-left-second-drop/evidence.json -
```
