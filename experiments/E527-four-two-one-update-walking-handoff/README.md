# E527 · Check the one-update-earlier walking handoff

R000 is the timing reference. E183 reaches the upper left side
on 6932 from a raw-24 jump begun on 6902, creating a useful
wide camera hold. E477's favorable walking geometry admits a
6931 handoff from A17 or A19 on 6901. That calculation grants
running cap on all approach updates before takeoff. To select
the walking jump, one of those updates must have already put
the real speed cache below 25. Quantify what that costs from
the measured cap shelf and test the closest real inputs.

## Bounds

1. Authenticate E218's original-start X748.0625/Y112/raw40
   frame 6896 and E183's verified 6932 walking handoff.
   Read `CheckForJumping`, `X_Physics`, `OnGroundStateSub`
   and `DoFootCheck`. On uninterrupted ordinary ground the
   cached speed equals absolute raw speed. Compare the last
   four steps into 6901 with a walking cache, giving all
   earlier steps cap and the final step its largest allowable
   forward speed. Grant raw 24 on all 23 following steps to
   the candidate 6923 Y53 foot. Verify both E477 profiles.
   Track the X792 requirement for the X680 camera and the
   X798 left-side threshold on 6931 separately.
2. From the E218 prefix try Left+Right+B on 6897–6900.
   After that row use Right+B, Left+Right+B or B alone until
   fresh Right+B+A on 6901, held for 17 or 19 updates.
   Then use Right+B through the first stop. On the update
   immediately after the expected 6923 deep foot use Left+B,
   then B alone to 6931. Allow 24 changed histories and
   8,100 native advances through 6938. Record the actual
   selected jump class, first foot and contact masks while
   preserving both ports, commands and opposed directions.
3. A real earlier inward side sample earns original-start
   FCEUX and a separate correct 47/0 check by 7160, World 8
   by 7710, playable 8-1 by 7912 and calibrated axe. Keep
   bulk evidence under ignored `local/experiments/E527/`.

The first comparison attains the charged X bound with an
actual west correction. Verify that diagnostic from the
original start through 6938, with its generated FM2 and
full trace kept in ignored output.

## Results

The 6901 walking jump has four grounded preparation steps
from the pinned shelf. E477's favorable bound gives all four
raw 40. Leaving the real final speed cache at 24 or less
costs at least 16/16 pixel on the last step. The earliest
6923 foot can therefore reach at most **X791.5625** before
collision, 7/16 pixel short of the X680 camera threshold.

Even granting all seven inward feet after the first west
correction and two more sixteenths of forward movement on
6931, the left-side probe can start no farther east than
**X797.6875**, 5/16 short of X798. This compares the two
ordinary running-shelf preparations for E477's hypothetical
walking-class handoff. An earlier displacement or contact
before the measured shelf is outside the bound.

The 20 distinct histories take **7,820 native advances**.
Fourteen select the walking jump and six retain a running
cache. Left+Right+B on 6900 and A17 on 6901 match the
charged bound at the first foot. The actual west correction
leaves **X790.5625/Y53 at camera X679 on 6923**. The side
check on 6931 leaves X796.5/Y65 with Right blocked. All 43
samples match independently pinned original-start FCEUX.
The local diagnostic is reproducible from the batch.
No earlier inward handoff or intended source replay qualifies.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E527-four-two-one-update-walking-handoff
python3 -B "$experiment/handoff.py" | diff -u "$experiment/evidence.json" -
```
