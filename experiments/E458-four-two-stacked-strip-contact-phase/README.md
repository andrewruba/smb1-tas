# E458 · Tune the first 4-2 stacked-brick contact

The parent record is R000. E311 takes the source pipe on 7161,
World 8 on 7711 and starts playable 8-1 on 7933. The earlier
boundary requires the intended 47/0 source by 7160, World 8 by
7710, playable 8-1 by 7912 and an earlier calibrated displayed axe.

E179's 6898 running jump has six eastward foot corrections by
6920, reaching X797.8125 with camera X680. The X798 side probe
misses by 3/16. E329's generous bound leaves the direct X680
handoff at least 1/8 short. One update later, the 6899 running
jump has time to prepare a faster first foot while keeping X681.
E220 and E337 vary the recovery from E218's fixed openings. Their
best held pose is X812.6875 with camera X681 on 6938. That is 5/16
short of a 132-pixel hold.

## Bounds

Use the original-start E179 west-camera movie after 6909 and the
64 E218 west-camera coast movies after 6908. Authenticate the
stock NES ROM, toolchain, terrain and full-RAM controls. Preserve
the 6898 and 6899 jumps and the 11-update A holds. Independently
vary effective horizontal and B input through the first foot
(6914 and 6915 respectively). Keep all FM2 command bytes,
controller 2 and simultaneous direction inputs.

Use the source order for dry friction, scroll and the three
background collision probes. No earlier head, ground or side
contact is in scope. Keep the E179 contact at camera X680 and
the 6899 contact at camera X681. A minimum pre-correction
fraction of X792.8125 for E179 and X793.75 for the 6899 jump
keeps the search close to the observed position margin. Compare
the six eastward contact updates with exact dry motion and all
horizontal/B choices. For the later contacts, reuse the E337
recovery through 6938, ignoring duplicate contact states from
E218. Compare stronger and tied held positions independently
of the model's optimistic pace to 6982.

Allow at most 6,000,000 exact checks and 180,000 states per
layer. Replay up to four novel leaders and one matched
unchanged comparison in pinned FCEUX from power-on through
6982. First compare the unchanged control to its archive.
Retain a tape only for a measurable gain at the hold or at
the bridge with equal or better camera separation. The real
bridge gate is X911.625 at raw 40 and 132 integer camera pixels.
A pass earns the source and World 8 timing replay. Keep bulk
receipts under ignored `local/experiments/E458/`.
