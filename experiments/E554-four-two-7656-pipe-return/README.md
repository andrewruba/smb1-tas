# E554 · Return from the 7656 right-pipe support

R000 is the timing baseline. Use the original-start E538 7628 roof
release. It reaches the World 8 room's right pipe at X948.6875,
Y128, raw −24, and force 64 on 7656. This is earlier than the
right-pipe starts tested in E530 and E539. Compare the first
stock-controller return from this particular support, including
a direct jump and a route with middle-pipe support.

In the verified game code, the ground movement routine sets facing
before applying friction. Airborne speed at or above 25 retains the
fast speed parameters. Solid head contact can end an upward jump.
The World 8 latch requires Down and both feet on the matching pipe
tiles. On a grounded update, a simultaneous horizontal direction
removes Down, while a landing update may accept Down+Left.

## Bounds

- Authenticate the archived E538 original-start RAM and its identical
  E122 movie input through the 7161 source. Use the E025 terrain at
  locked camera X770 and boot an unmodified candidate for validation.
- Use the actual 7656 support. Allow grounded directional and B
  controls through 7669 and a first jump through 7670. Use independent
  horizontal inputs during the first jump through 7667, then Left+B.
  The first A hold is 1–32
  updates. Allow up to eight updates after the first middle-pipe
  contact for a second fresh A with hold 1–5. Permit a walk-off as
  well. From 7710 through 7713, test Down and airborne Down+Left.
- Stop paths at side interference or depth past Y192. Keep exact
  movement state and sixteenths. Apply a favorable two-raw-unit west
  acceleration allowance up to the raw −40 cap to rule out paths
  east of X812.9375 at the 7713 deadline. Stop at ten million movement
  updates or 180,000 states in a layer and report any cutoff.
- Verify up to one candidate per route in both native NES playback
  and pinned FCEUX. Track pipe latch and first playable 8-1 through
  7940. Compare with the existing 7711 and 7933 measurements. Time
  a full run only if it reaches the earlier playable 8-1.

## Results

The exact comparison completed 1,175,589 movement updates with
a peak of 39,427 states. The favorable acceleration allowance
puts the original 7656 support at X817.1875 on 7710, 4.25
pixels east of the legal mouth limit. The bounded inputs put
the westmost grounded Down check at X813.75 on 7712, another
13/16 pixel short of the mouth on that update. The direct
jump produced zero entries by 7713.

The [middle-pipe movie](candidates/middle-7713.fm2) takes A
on 7659–7660, lands on the middle pipe at X891.25 on 7681,
and takes A again on 7688–7691. Down at X811.25 and Y128
latches World 8 on **7713**. Pinned original-start FCEUX
agrees with all 60 shared native RAM samples. This route
reaches playable 8-1 on **7933**, tying the existing section
start despite latching two updates later than E122. The
position result and movie apply to the E538 7656 support.

[Compact evidence](evidence.json)

```sh
set -o pipefail
experiment=experiments/E554-four-two-7656-pipe-return
python3 -B "$experiment/return_from_support.py" | diff -u "$experiment/evidence.json" -
```
