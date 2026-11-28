# E258 — Carry right-facing acceleration phases through the 1-1 stairs

R000 starts playable 1-2 on 2486 and finishes at the displayed axe on
17,868. E235 keeps rightward movement through the direct flag grab and
misses the X3267 castle probe on 1413 by a quarter pixel. The same ending
path can reach the previous interval if it writes the timer by 1816.
The target is actual playable 1-2 on 2465 or earlier. Any earlier split
earns a retimed movie and calibrated original-start FCEUX verification.

## Starting state and hypothesis

The [E090 faster surface movie](../E090-one-one-surface-lead/candidates/faster-surface-start.fm2)
has right-facing Mario grounded at X2884.0625/Y144 with raw and cached
speed 40 on 1172. E164 begins its jump search after 1201. E256 and E257
change later stairs, and every E257 direct grab retains leftward movement.
An earlier first jump can reach Y96 on 1198 without changing the surface
pace, opening a jump from that support on 1199. The current hypothesis
uses the resulting right-facing descent to change the flag-base contact.

Use A alone on 1173–1185 and neutral on 1186–1198. Use Right+B from
1199 through 1278, with A added on 1199–1206 and 1220–1229. The movement
calculation predicts Y48 support on 1217 and X3149.0625/Y149 on 1278.
`CheckForJumping` uses cached speed for the arc. In `X_Physics` the
right-facing running pose uses the undoubled friction adder 228.
`ImposeFriction` can change the stored acceleration remainder at cap
while a neutral directional update preserves it. `DoFootCheck` and
`HandleClimbing` govern the final support and narrow pole contact.

## Bounded comparison

1. In the native V2 harness, branch after 1172. Compare 64 preparations
   by removing Right from the first 0–63 frames in this ordered list:
   1200–1216, then 1221–1272. Preserve A and B. Pin the exact parent
   movie and the saved FCEUX observation at the branch. Check 1198,
   1217, 1272, and 1278 in the live game. The full-speed calculation
   predicts 64 distinct right-facing acceleration phases. Include direct
   and restored controls and preserve movie commands and controller 2.
2. From measured frame 1272 poses, model every combination of Left and
   Right with B held for six updates. Keep A released. Check the inherited
   arrivals and the terrain probes against the signed movement calculation
   and loaded level columns. Screen at most one million approach advances.
   Retain exact-deduplicated Y149 arrivals on 1278 between X3148.5 and
   X3149.0625, fully right-facing with speed and cache 40. Exclude exact
   overlaps with the E164, E208, E248, E256, and E257 archives. Replay
   up to 768 novel arrivals in the native harness and compare every pose
   with the model. If the limit is reached, preserve the range of X positions
   and report the omissions. Use measured poses for the flag screen.
3. Use the verified E127/E167 contact model and the E235 grounded-state
   treatment through 1289, with up to 24 million advances and one million
   live poses. Replay up to six distinct leading paths through 2520. Measure
   the actual flag, castle task, timer write, and playable 1-2. Independently
   replay the leading movie from power-on in pinned FCEUX. If a lead crosses
   the split, realign the stock suffix at the playable boundary and measure
   the full displayed-axe endpoint and ending before reporting a run gain.

Keep generated inputs, bulk observations, and trial movies under
`local/experiments/E258/`. Keep simultaneous directions intact throughout.
