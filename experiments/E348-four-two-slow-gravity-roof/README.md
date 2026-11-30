# E348 · Check the 4-2 roof return with a slower retained fall force

E122 and E311 latch the World 8 pipe on 7711. An equivalent
latch by 7710 can catch the earlier playable 8-1 start on 7912.
Require the actual destination and playable split, then the
calibrated original-start axe for a complete run claim.

E342, E343 and E345 use the dry running fall force 144 for their
grounded no-jump run-offs. In the verified `PlayerPhysicsSub`,
the cached-speed jump class writes
`VerticalForceDown` to 96 or 112 for a walking or standing
jump. `LandPlyr` clears vertical speed and movement force.
`FallingSub` then uses the retained falling force when
Mario leaves an edge without a jump. At lower gravity Mario
has more airtime to turn, which may change the position and
speed at the first right-pipe support. The extra time also
costs supported return updates. E118's fresh-hop witness
confirms a force-96 corner correction and supplies a control.

## Bounds

Use E342's pinned E122 trace and E025 loaded warp-room geometry.
Verify E118's force-96 foot checks and the known force-144 dry
collision profiles. For each force 96 and 112, start grounded
at Y32 and Y speed and velocity fraction zero. Compare all
256 vertical position-fraction bytes, grouping only profiles
with the same per-update tile rows, landing decisions and
first pipe-height sample.

Use E342's relaxed dry horizontal rules, including both moving
directions at zero raw speed, the actual feet-before-sides probe
order and the independent east-wall bound. Grant every positive
first-departure X/speed pair allowed by the roof edge and running
cap. Start at the earliest physical departure 7626, but also
compare the admissible ground pairs from the running-position
ceiling at 7620 for each later date through 7635. Relands after
departure end a branch. At pipe height grant the relaxed
westward acceleration and any one-pixel correction used by E342.
Report the best support and the best bypass separately. A later
departure for the same pose and fall profile cannot gain time.
Use up to 28 million movement checks and 60,000 states per layer.
Report incomplete classes explicitly.

If the relaxed comparison permits a qualifying position on 7710,
test up to 512 controller histories with a slower earlier roof hop
and reland from E310, then an ordinary run-off in the matching
date band. Check the actual retained fall force and X position,
using no more than 150,000 native advances. Independently pin useful
changed moves in FCEUX. Any new earlier World 8 entry requires a
full timing replay. Preserve both controller ports and all commands
except the named controller 1 masks. Keep bulk output in ignored
`local/experiments/E348/`.
