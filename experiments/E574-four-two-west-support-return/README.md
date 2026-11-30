# E574 · Retune the return after the westward right-pipe support

R000 is the timing reference. E569 retains a one-sixteenth
westward lead over E556 at the actual 7660 Y128 right-pipe
support. It enters World 8 on 7712 with E556's fixed later
inputs. The faster E122/E518 route still enters on 7711.
Test the new physical support independently of that borrowed
suffix, including the fractional force retained from the fall.

Stock pipe entry depends on both foot probes and effective Down.
Grounded Down with a direction cancels the directional bits.
While landing, Down+Left can still steer. An earlier grounded
preparation or a force change on the fall can affect how
quickly Mario returns to raw −40 without an extra side stop.

## Bounds

1. Authenticate E569's original-start replay, the exact
   source prefix through 7161, camera lock X770 and the E025
   terrain. Compare the last seven observed capped vertical
   updates. Add or remove Left on those updates, with the
   other held inputs preserved, to produce the eight usual
   capped force phases at the observed X936.1875 support.
   Keep only phases sharing the measured movement and terrain
   except for force. Replay all eight fall sequences through
   the footing, in one native batch within 8,000 advances.
2. From each phase compare E554's ordinary ordered movement
   and direct and middle-pipe return. Allow ordinary grounded
   preparation and a fresh A through 7672. Compare independent
   first-air direction through 7672, then Left+B. Allow one
   optional middle support and fresh A after up to eight
   ground updates, with 1–5 A or a walk-off. Try standard
   Down and airborne Down+Left from 7710 through 7712.
   Exclude side resets and depth past Y192. Use the same
   favorable signed acceleration and cap prune, at most
   2.5 million movement updates and 150,000 states per phase.
   Report incomplete comparisons. Rank by earliest actual
   modeled latch, X on 7710 and latch X. Keep the recorded
   E569 and incumbent E518 positions as separate references.
3. A new earlier latch or a clean earlier fraction at cap
   qualifies for one native tape and an original-start FCEUX
   replay through 7940. Also qualify a tie on all horizontal
   checkpoints if it reaches stable left-pipe support by 7710.
   For that tie, test the ground approach with Left+B on 7711
   and Down on 7712. Observe actual World 8, preserved
   source and playable 8-1. An early scoring candidate earns
   calibrated displayed-axe verification. Preserve both
   ports, commands and opposing pads. Keep bulk work ignored.

## Results

The restored control matches all 59 ordered updates from
the capped fall through World 8 entry. The eight fall tapes
use **7,723 native advances** and produce forces 16 through
240 in steps of 32. All reach X936.1875/Y128 at raw −24 on
7660. The return comparison completes **7,502,457** ordered
updates with a peak of 49,622 states. Each starting force
yields a correct 7712 entry. Force 16 preserves the most
westward position at raw −40.

The [retuned return](candidates/retuned-return.fm2) changes
only the coast on 7672, the A release on 7691 and the Down
tap on 7710. The last hop is shorter. It brings Mario onto
the left pipe two updates sooner, keeping E569's 1/16-pixel
lead over E556 through World 8 entry. Original-start pinned
FCEUX matches all 62 native RAM samples. Both movies enter
World 8 on 7712 and give playable 8-1 on 7933.

| Checkpoint | E569 control | E574 return |
| --- | --- | --- |
| First left-pipe footing | 7712 | **7710** |
| X/Y on 7710 | 816.125 / 122 | 816.125 / 128 |
| X/Y on 7711 | 813.625 / 126 | 813.625 / 128 |
| World 8 latch X on 7712 | 811.125 | 811.125 |

The grounded 7711 sample remains 11/16 pixel east of the
X812.9375 pipe threshold. Even the favorable start-to-gate
pace projects X814.6875 on 7710, 1¾ pixels east. E518's
verified 7711 latch remains the fastest. With the landing
now in place, this particular return needs an earlier or
more westward right-pipe support to challenge the rule.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E574-four-two-west-support-return
python3 -B "$experiment/west_support.py" | diff -u "$experiment/evidence.json" -
```
