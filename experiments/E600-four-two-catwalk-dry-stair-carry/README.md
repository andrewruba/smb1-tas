# E600 · Carry the catwalk fraction into a dry 4-2 stair landing

Use R000 for timing. E598's two real direct catwalk
arrivals stand on 7431 at X469.5625/Y32, carrying
vertical fractions 32 and 136. E564's matched return
has fraction 160 before 7466. Stock `InitJS` clears
the vertical accumulators on a fresh jump. The E598
splice starts a jump on 7466 and erases this difference.
`FallingSub` and `LandPlyr` instead retain the position
fraction on a dry walk-off and shallow support.

The catwalk ends at X560. The lower pipe ends at X608
and the player travels beyond it before a dry fall can
reach its Y128 footing at cap. A later dry descent may
still reach the first stair at Y160. The next vertical
wall begins at X656 and its right-side probe starts
at integer X643. The Y row and foot priority decide
whether that side is live. Test a small cap-line offset
before this foot and side sequence, then compare a
renewed upward jump from any useful early footing.

## Bounds

1. Authenticate the E598 and E564 matched original-start
   and native traces, the intended 7161 source and 7236
   room, and the loaded E025 catwalk, lower pipe and
   stair. Require the same raw-40 motion at 7465 and
   the actual recorded carry bytes. Verify both jumps'
   exact original reset and compare the no-A dry path
   with Right+B from 7466 through 7515.
2. From the matched 7465 roots, vary at most one
   Right+B update independently on 7466–7470 and
   7494–7505, using B alone or Left+B. Cover all such
   paired substitutions, plus independent single
   substitutions and the unchanged dry path. Keep
   trajectories within 8/16 of cap X until a measured
   obstacle contact. Compare first Y144/Y160 stair
   support, its X, raw speed, force, vertical carry
   and side correction. Allow at most 90,000 modeled
   movement checks. If the 7466 run-off position
   matters, include one B-only change on the actual
   7465 input in a separate comparison with at most
   15,000 movements. Validate each kept recipe against
   the same local ordered terrain.
3. A dry footing retaining cap, or earlier useful
   support with a recovering speed, qualifies for up
   to two renewed-jump roots. Test a fresh A within
   four updates of real support, held 1–32 updates.
   Then from up to four distinct Y96/Y112 footings
   test one more fresh A within three updates, held
   8–24, ending at first main-roof support or 7596.
   Allow 50,000 movement checks. Compare the actual
   roof against E568's cap line and the two known
   fall signatures. Only a genuinely better or
   mechanically distinct return state earns later
   brake/drop tuning.
4. Replay up to three changed schedules and a
   restored control within 10,000 native advances.
   Verify one useful dry footing or cap-speed
   continuation in original-start FCEUX. Preserve
   both ports, commands and facing inputs including
   simultaneous directions. If a comparison reaches
   the earlier gate, verify World 8 by 7710, playable
   8-1 by 7912 and the calibrated displayed axe.
   Keep bulk work ignored under E600.
