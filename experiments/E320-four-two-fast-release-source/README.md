# E320 · Take the fastest second-strip release to the 4-2 source pipe

The E311 remake takes the correct 4-2 source pipe on 7161, the
World 8 pipe on 7711, and reaches playable 8-1 on 7933. Test for
source entry by 7160 with the intended 47/0 destination held through
descent. Measure the actual room and next playable level. The
calibrated displayed axe and ending establish any full-run gain.

## Starting state and hypothesis

E195 kept an earlier second-strip release at X918.0625 on 6982,
at running speed with 129 integer camera pixels. It stops before
the gap. The plant-free E128 gap line is about three pixels behind
at that time and reaches the mouth early with 131 camera pixels,
too close for 47/0. E222's stopped-run bound uses the slower E218
bridge. It excludes a first stop on 7152 from that position by
3/16 pixel. E077 replays west-lip footholds from another route,
starting much farther west than the upper lip. A faster live
approach from E195 could afford an earlier stop near the final
pipe, while the side timer can hold the camera during recovery.

Start from the original-start pinned E195 `earlier-release.fm2`
on 6974 at X898.75/Y176, raw speed 35 and camera X769. Verify its
hash and check the native control against the original 6974–6982
RAM. Use E128's plant-free arc as an observed geometric control.
Inspect the verified `ScrollHandler`, `DoFootCheck`, `ImpedePlayerMove`
and `HandlePipeEntry` before scoring any early position.

## Bounded trial

1. From 6974, use Right+B with A for eight updates from 6975–6979,
   then for 20 updates from 7000–7004. Run the 25 schedules through
   7059. Use at most 10,000 native advances. Keep up to six live,
   running far-floor roots that can
   reach the later source region at sufficient pace. Retain distinct
   camera separations and enemy occupancies alongside X.
2. From each retained root, use continuous Right+B and jump on
   7060–7063 for 25 or 27 updates. Put Left+B before a second jump
   on 7097–7102 lasting 12, 16, 20 or 23 updates. Run at most 1,152
   controller schedules through 7148 and 155,000 native advances.
   Keep up to three live roots by
   source position, destination, camera, vertical pose and speed.
   A root needs a viable horizontal bound to the 7160 pipe; preserve
   both a favorable running approach and a viable low contact if
   either is observed. Use the west-contact geometry of E222 as a
   necessary screen. Its hypothetical +1 corrections are allowances
   for ranking and do not count as achieved movements.
3. Continue selected near-pipe roots using either their inherited
   input or independent late brake schedules. Try each brake start
   on 7149–7155 with one to three updates of Left+B or Left+Right+B,
   then use Right+B or B alone. Try these with no fresh jump and with
   a one-update A press on 7149. Independently pulse Down on
   7158–7160. Run through 7245 to observe the whole descent and
   playable destination. Use the original commands and controller 2
   for each movie. The cap for this arm is 1,530 schedules and
   200,000 native advances, including controls and prefixes.

The bounded harness is suitable for all three sets. Independently
replay up to two leading live outcomes from power-on in pinned
FCEUX, through 7940 for a correct destination. Any new earlier
playable 8-1 earns a calibrated original-start finish and ending
check. Keep trial dumps and unselected movies in ignored
`local/experiments/E320/`.
