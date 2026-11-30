# E340 · Compare different contact geometry at the second 4-2 strip

E311 enters the correct 4-2 source pipe on 7161 and the World 8 pipe
on 7711, then starts playable 8-1 on 7933. The earlier comparison
needs source destination 47/0 by 7160, World 8 by 7710, and playable
8-1 by 7912. The 6982 bridge screen requires X911.625 and 132 integer
camera pixels. Verify an earlier split at the calibrated axe before
counting a run gain.

## Starting state and hypothesis

Start on the pinned E130 `fast-descent.fm2` at X810.5625/Y176
and raw speed 40 on 6921. E224's joint recovery begins at the
6940 Y118 stop, with the camera at 745. Its last held X876.75 on
6963 is 1/4 pixel shy of X877. E307 covers the same geometry with
right facing. E154 verifies a first inward foot response from a
different side stop, and E178 varies crest steering over fixed
jump profiles. A different jump phase can give an extra correction
or put the floor closer to the final upper side correction. A
more western first stop helps only if it keeps enough inward
contact and bridge pace.

Check `JumpSwimSub`, `DoFootCheck`, `DoPlayerSideCheck`, and
`ImpedePlayerMove` in the verified PRG0 source. Use the measured
E224 brick and floor geometry, including the order of both foot
probes before the side probes. Track vertical speed and fraction
and the actual end of the last camera hold.

## Bounded comparison

1. Screen observed live upper-strip contacts in the E130 edge,
   E154 early-launch and E178 crest archives. Check run, trace,
   and selected movie hashes. Keep the first low foot or side
   stop in each history, together with its complete movement and
   vertical state. Keep distinct vertical geometries, preferring
   at most four poses per geometry with the greatest camera-relative
   position. Include the pinned E130 and E154 controls.
2. Compare fresh jumps on 6923–6926 from the E130 floor. Use an
   uninterrupted A hold of 6–15 updates, or 8–11 updates with one
   A release on the third or fifth update. On the update before
   launch try Right+B, Left+B, or Left+Right+B. Use sustained
   Right+B otherwise, or add one two-update Left+B pulse at a
   relative offset of 3, 6, 9 or 12. Keep A independent of steering.
   Use the bounded controller harness through 6952. Cap changed
   histories at 1,000, with direct and restored controls and at
   most 50,000 native advances. Preserve both controller ports and
   all movie commands. Collect the same first-stop observations.
3. For up to 24 distinct starting poses selected from these sets,
   vary all effective direction and B masks through descent and
   the last held update, and the E224 grounded masks and up to
   one late fresh jump if its path is clear of the bricks. Use
   the same fixed vertical recurrence until the lower floor; report
   different vertical contacts outside this recovery separately.
   Validate the recurrence against the two pinned controls. Merge
   exact states, with a 160,000-state layer limit and five million
   total modeled advances. Score both the 132-pixel hold and the
   optimistic forward projection on 6982. Native-replay up to six
   qualifying or otherwise improved holds through 6982, checking
   the retained trajectory. Independently pin a useful witness
   and any actual bridge qualifier using original-start FCEUX.
   A measured joint pass earns a separate source-pipe continuation.

Keep exhaustive observations and unused exports under
`local/experiments/E340/`.
