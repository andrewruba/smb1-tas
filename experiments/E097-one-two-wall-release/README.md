# E097 — Release Left before the second 1-2 wall correction

## Hypothesis and objective

R000 crosses X2688 on frame 3594, enters the World 4 warp pipe on 3766,
and starts playable 4-1 on 3981. Under the measured E011 loading phase,
entry by 3758 could start playable 4-1 on 3960. Compare actual 4-1 timing
and the calibrated original-start displayed axe before promoting a record.

E087 crosses X2688 on 3590 but reaches the roof departure with camera
X2694 on 3662, two pixels behind R000. On 3586 Mario is grounded at
X2686.5/Y64 with raw X speed 2, fractional force 36, and side timer 15.
Its second Left+Right update on 3587 corrects him one pixel to the right,
sets raw X speed to zero, and refreshes the side timer to 16.

The [verified game listing](../../docs/GAME_CODE.md) shows that
`ImpedePlayerMove` can clear raw speed and set the timer when it shifts
Mario, while its direction check can skip the shift for positive speed
at the other side of the wall. `ScrollHandler` suppresses camera movement
while the timer is nonzero. Releasing Left for Right+B on 3587 might
preserve positive speed and let the existing timer expire on 3601, two
updates ahead of E087. The earlier batch used two or four Left+Right
updates at this step. E087's later running changes began after 3587.

## Reproduction and search bounds

Branch after input row 3586 of the [E087 early-crossing movie](../E087-one-two-early-seam-rebound/candidates/stock-clock-early-crossing.fm2).
`release.py` checks the FM2 SHA-256. The bounded headless search and
original-start replay use the unmodified US/Japan PRG0 ROM and the
[pinned toolchain](../../docs/SETUP.md). Emulator state is observed read-only.

Try all 216 sequences on 3587–3589 from Right+B, Right, Left+Right,
Left+Right+B, Left, and neutral. Hold Right+B on 3590–3662. Preserve the
original start, all movie commands, and controller 2. Observe crossing,
side timer expiry, and X, speed, and camera through frame 3662, plus the
automatic baseline and restore controls. Compare camera and Mario's
position jointly, since the return path has to both scroll to X2816 and
get back to the correct pipe. An improved roof state earns a bounded
warp-room continuation defined after measuring the approach.

```sh
python3 experiments/E097-one-two-wall-release/release.py
```

Raw results and trial movies go to ignored `local/experiments/E097/release-001/`.

## Results

Pending. [Selected measurements](results.csv).
