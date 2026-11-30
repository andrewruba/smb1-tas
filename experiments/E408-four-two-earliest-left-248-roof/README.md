# E408 · Reach the earliest 4-2 roof facing left in the 248 signature

The verified World 8 pipe latch is 7711 and playable 8-1 starts
on 7933. A correct latch by 7710 can catch playable 8-1 on
7912. Verify the actual pipe, playable split and calibrated
displayed axe from the original start.

E400's pinned `west-lip-248-roof.fm2` first reaches X692.0625/Y96
on 7520 at raw and cached speed 40 and force 100. It uses a
one-update A press on 7522, settles on Y64 on 7533 and uses a
two-update A hold on 7534–7535. It reaches Y32 at X757.0625
on 7546 with rightward facing, raw speed 40, horizontal force
140 and stored vertical fraction 136. This fraction has the
248 fall signature. E400 compares this one east-facing force
with E345. E406 tests all 64 left-facing forces after a reland
on 7569, 23 updates later.

Before the first stair jump, four ordinary air coasts each omit
a 228-force increment while preserving speed and the held A.
The predicted force on 7520 is then 212. A Left+B input on
7521 can debit 208 and set leftward facing at raw speed 40.
The two inherited fresh jumps can keep that facing through
the earliest Y32 support without an intervening ground input.

## Single pinned controller witness

1. Authenticate the E400 retained 248-signature movie,
   original-start FCEUX receipts for the floor and roof
   approaches, pinned PRG0 ROM and E025 roof geometry.
   Recheck the 7484 launch and 7520 support, all three stair
   land dates, cache class, side bits and full X pace.
2. Replace Right+B+A with B+A on 7485–7488 and Right+B with
   Left+B on 7521. Preserve the original A1 on 7522, A2 on
   7534–7535, every other row, controller 2 and all FM2
   commands. Run one changed movie through 7546 with the
   direct and restored native controls within 10,000 advances.
   Independently replay it in pinned FCEUX from the original
   start. Check the predicted force 212 on 7520 and force 4
   after the full-speed left turn. The hypothesis requires
   X757.0625/Y32 on 7546, raw and cached speed 40, facing
   left, moving right, force 140 and stored fraction 136.

## Conditional force and release comparison

1. Reuse the authenticated E401 cap-preserving Right/coast
   windows before 7521. Map all available 7520 forces and
   keep the compatible values for the 7521 turn. During both
   fresh jumps, compare Right with no horizontal input on
   measured cap-preserving rows while holding the same A/B
   bits. Retain one actual controller preparation per supported
   roof force. Verify the whole prefix preserves X, raw and
   cached speed, the required motion fields and fall signature.
   Allow at most 64 preparations and 30,000 represented
   prefix updates. Keep any unsupported grant distinguishable.
2. Reproduce the 416 E345 exact releases on 7630 and 528 on
   7631 with the existing 18-million backward fall limit per
   cohort. Use E397's exact grounded movement and position
   bitsets from the pinned left-facing support, with all 64
   four-aligned force residues. Preserve both simultaneous
   direction pairs. End the ground search at the first ordinary
   fall. Allow up to 48 million forward represented updates,
   225,000 states per layer and 120 seconds. Report any cap
   and any overlap with the previously measured scopes.
3. An exact winner with a controller-backed prefix earns up to
   four changed native histories through 7935, with at most
   10,000 advances per distinct prefix replay. Recover the
   actual controller preparation, turn and fall inputs and
   require warp control 6 and camera X770 before release.
   Check actual World 8 by 7710 and playable 8-1. Pin up to
   two actual qualifiers from the original start through the
   calibrated displayed axe. Keep bulk evidence under
   `local/experiments/E408/`.

This comparison fixes the earliest full-pace left-facing Y32
support in the 248 signature. Other coordinates, a fresh roof
jump and any prior roof departure remain separate.
