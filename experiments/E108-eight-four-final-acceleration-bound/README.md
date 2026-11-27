# E108 — Bound ordinary acceleration after the last 8-4 pipe

R000 starts the final room on 17589 at X4152 with zero horizontal speed
and reaches raw speed 40 on 17621. On 17866 it is at X4802.5625.
The right-foot probe adds 12 and the axe tile begins at X4816, so an
ordinary axe contact on 17866 needs at least 1.4375 pixels of added
progress. The calibrated displayed record is 17868.

E004 and E035 tested fixed controller sequences. E037's beam found a
transient 1/8-pixel lead. Test whether **any** ordinary acceleration
sequence could supply the necessary lead if the horizontal rules could
switch freely between ground and air, even with no corresponding
normal jump or landing. A preliminary source calculation suggests the
bound is close enough to merit an archived and independently checked model.

## Finite model

Use R000's original-start pinned FCEUX trace on 17589–17867. Verify the
trace and movie hashes against their reports. Model the game state after
17589. On 17590–17621 apply every horizontal input combination, B,
Down, and Up. Allow ground/air at horizontal physics independently of
the pre-physics Down filter. This also permits every effects class of
the A button in the modeled horizontal update. Controller inputs that
pause or leave normal dry-land gameplay are outside this model.

Use the PRG0 implementation of `PlayerCtrlRoutine`, `X_Physics`,
`OnGroundStateSub`, `LRAir`, and `ImposeFriction`. Track actual signed
speed, force, cached absolute speed, facing, moving direction, the
nonzero state of RunningSpeed and the running timer. Keep only the
most advanced X for each identical movement state and frame, since
none of these modeled calculations read absolute X. Use the original
integer updates and count exact positions in sixteenths of a pixel.

Check the step against every R000 update from 17590 through 17626 and
the selected E037 final-room replay. With observed input and movement
dispatch, require agreement for X and all seven modeled state fields
on every in-scope update. Compare every model maximum to R000.
Stop with incomplete evidence above 350,000 states or 80 million
distinct transitions. Carry the last lead through 17866 only after
checking the retained R000 trace moves 2.5 pixels on every intervening
update. A model reaching the 1.4375-pixel threshold would earn a distinct
test for actual grounded/airborne feasibility. The model alone cannot
demonstrate controller reachability or a timing improvement.

This bound excludes geometric position writers, alternate room
entrances, collisions that alter velocity or footing, and earlier
progress before 17589. It adds no new emulator inputs. Report the
observable position gate separately from the displayed endpoint.

```sh
python3 experiments/E108-eight-four-final-acceleration-bound/model.py
```

Large model output, if needed, stays under `local/experiments/E108/`.
