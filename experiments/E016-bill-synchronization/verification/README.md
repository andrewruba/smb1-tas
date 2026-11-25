# Independent FCEUX checks

Both selected movies reach correct8-3 readiness at13185,63 frames later than
R00013122. They have different routes and ending costs:

- `pace-control/candidates/direct-ordinary-no-fireworks.fm2` reaches ordinary
  pole control12374 with clock342, lowers the flag and walks to the castle.
  This is101 frames earlier at the pole than R000, but the next level is later.
- `synchronized-ending/candidates/synchronized-no-fireworks.fm2` fires the lower
  Bill right12290, stomps it12537, and goes directly to ending engine5 at12541.
  Clock335 selects no fireworks; Mario stays near the pole and skips the castle
  walk. It improves E015's alternate route by147 frames, while remaining63 later
  than R000. Its deliberate delays are quantified in the arm report; this is
  not a natural-pace or record improvement.

The reused E015 `milestones/timer_watch.py/.lua` is read-only and pins FCEUX,
ROM and settings. `validation.json` preserves commands/hashes and computed
outcomes; `checkpoints.csv` and `events.csv` retain decisive states. No death is
observed before the target in either replay. These are section validations;
the inherited later input suffix is not certified to finish the whole game.
Full traces and screenshots remain in ignored `local/experiments/E016/`.

## Earlier-history setup validation

`upstream-validation.json` and `upstream-checkpoints.csv` independently retain
both changed-history movies from original start through12300. Neither dies in
the recorded11500–12300 window; these are setup checks, not completed sections.
The transient lower allocation12207 redirects the paratroopa to slot3 on12208,
then rejects its shot and leaves slot1 free by12223, but resets the lower timer.
Mario is only0.125 pixels behind R000 at12280. Keeping Goomba1 alive prevents that
premature reset and still gives paratroopa3, but the accepted lower flight12225
ties R000. Upper flight12243 is8 frames earlier; it is at the wrong height for
the usual lower Bill setup. No earlier useful lower shot is established.

## Completed half-pixel trajectory

`phase-validation.json` independently verifies `phase-lead-complete.fm2` from
original start. Its lower Bill retains a0.5-pixel lead; direct comparison against
R000 on12400–12470 appears in `phase-comparison.csv`. The repaired route stomps
at12473, enters engine5 at12477/Y165 with clock338, selects no fireworks, skips
the castle walk and reaches8-3 at13122. Selected states are in
`phase-checkpoints.csv`.

The calibrated full replay also completes: underwater ready16719, axe17867,
displayed finish17868, final ending18757. The three inspected finish images show
sprites disappearing17868 and returning17869, matching E001. Raw measurement,
commands, hashes and local screenshot hashes are retained in the validation;
`phase-full-events.csv` preserves event counts. This is a full-run tie, not a
new project record. Screenshots/full traces remain local and ignored.
