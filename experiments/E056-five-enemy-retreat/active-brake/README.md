# E056 active braking continuation

Parent is the completed E056 retreat (`192b72e`, local retreat48-002), not its
post-death state. Preserve its exact original-start input prefix through7710.
The source model and observed falling coast motivate one changed history:

- Left7670–7710 inclusive (41frames).
- Right7711–7730 inclusive (20frames).
- Neutral elsewhere in the512 inserted rows; original donor suffix7982 onward.

The scoped model predicts Right braking will permit a Y96 landing followed by a
Y112 stop nearX3372.25. This is not measured yet. Existing slot4 approaches that
stair from the right, so a static hold is not assumed safe. The objective is a
living grounded high-stair checkpoint with zero horizontal speed, followed by
observation of real replacement and contact events through7900. No castle
overwrite, next-section saving or full-run saving is claimed.

One original-start pinned FCEUX replay; same7900-frame horizon and633 snapshots
as the parent. Compare443 full-RAM prefix snapshots through7710. The frozen
`plan.json` and `definition.json` specify movie, source and runtime hashes. The
worker is byte-identical to E056's first observer. Driver/checker changes are
the declared input schedule, reference, arm name and prefix comparison length.

Use the existing required desktop/display permission established by the earlier
SDL initialization failure. No automatic retry. Keep large outputs local-only;
separately commit any later input change after inspecting the living checkpoint.

```sh
python3 experiments/E056-five-enemy-retreat/active-brake/observe.py --check
python3 experiments/E056-five-enemy-retreat/active-brake/observe.py --wait 512 --out local/experiments/E056/active-brake-001
```

Completed7900frames,633snapshots and443fullRAMprefixpairs. The predicted stop
X3372.25/Y112 is observed7740, with all360 changed-path model fields matched.
Slot2refills7752 atX3329; originalslot4killsMario7793. No castle object loads.
See evidence.json and check_results.py. This is a reachability fixture on a slower donor;
R000 remains the timing benchmark. See parent results for the historical failure.
