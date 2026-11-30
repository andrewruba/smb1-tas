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
  controls until 7670, independent horizontal inputs during the first
  jump through 7667, and Left+B after that. The first A hold is 1–32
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
