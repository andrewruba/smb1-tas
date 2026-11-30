# E337 · Steer through the first 4-2 strip's deep foot contacts

The E311 route enters the correct source pipe on 7161 and the World 8
pipe on 7711, then reaches playable 8-1 on 7933. For an otherwise
equivalent transition the target is World 8 pipe entry by 7710 and
playable 8-1 by 7912. E220 reaches X812.6875 with camera X681 on
the last held frame, 6938. Its bridge has enough speed and position
to attempt the earlier source pipe, with one integer camera pixel
still missing.

## Starting state and hypothesis

Use the exact full-RAM observations and controller histories from
E218. Read the ordinary dry jump and the two collision paths
(`PlayerCtrlRoutine`, `DoFootCheck`, `DoPlayerSideCheck` and
`ImpedePlayerMove`) in the verified PRG0 source. Deep descending
feet use the updated moving direction to determine the correction.
After a leftward raw speed update, Mario can continue taking inward
corrections at zero speed. Horizontal input can change the stored
force without spending a correction. E220 varies the recovery
starting at 6922 while E329 bounds the direct consecutive-correction
handoff at camera X680. Test the inputs during the earlier feet,
jointly with the entire held recovery, at camera X681 and X682.

## Bounded comparison

Find each first upper-strip stop in the two E218 native batches while
preserving every distinct movement and vertical phase across the
64 coast choices. Validate the model against these stops' inherited
foot and side updates, as well as the two original-start pinned
witnesses. Compare all horizontal direction and B classes from the
first stop through the end of the upper strip's deep-foot band. Use
the verified fixed dry vertical profile for each root and resolve
the feet and sides in game order. Retain exact movement states.
Reject a root on terrain departure or changed vertical contact
outside this fixed-arc comparison and count those exclusions.

Pass qualifying handoffs to the E220 held-recovery calculation,
allowing its ground masks and one fresh A on the lower row. Score
separation at the last held frame and the optimistic running pace to
X911.625 at 6982. Compare at most 500,000 states per layer and
eight million total advances. Test up to eight qualifying or close
controller histories with their inherited bridge jump and one-update
bridge jumps on 6944–6946. Independently replay useful changes from
power-on in pinned FCEUX. A bridge with 132 camera pixels and
sufficient pace earns a source-pipe continuation. Preserve both
controller ports and all movie commands. Keep trial output under
ignored local/experiments/E337/.
