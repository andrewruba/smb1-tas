# Independent original-start FCEUX evidence

`camera-validation.json` confirms that the repaired 4-2 acceleration route
reaches the wrong warp at 7238, nine frames earlier than R000 and two earlier than
E008's retained best. Correct 8-1 readiness remains 7933. The full movie completes
at the calibrated 17,868 displayed frames, with axe 17867 and ending 18757. Three
finish images were viewed; sprites disappear 17868 and return 17869. This is a
full-run tie. Commands, tool/movie hashes and screenshot hashes are retained.

The paired recovery-only trace isolates the faster acceleration: speed 40 at 6827
versus 6833 in the verified E008 parent; X 557.25 versus 554.8125 at 6843. The combined
route also retains an earlier local clip state. `camera-checkpoints.csv` keeps
the meaningful milestones, rather than treating all local gains as additive.

`physics-effects-validation.json` independently confirms both force effects:
free coasting-phase preparation leads to 1.9375 px after the 1-2 clip, while adding
Right at the 8-4 landing wraps away a useful fraction and loses 0.5 px. These are
local diagnostics, not certified complete routes. Selected states and original
baseline instruction snapshots are committed; full traces remain ignored under
`local/experiments/E017/`.

The baseline instrumented replay matches all 20 shared fields against E001's
original calibration trace on every one of 17,868 frames. Its instruction hooks
only read state. The archive scripts verify trace/movie hashes, observed events,
and the complete destination predicates before writing these small reports.

## Completed transfer and collision checks

[Continuation verification](continuation-validation.json) and its
[selected checkpoints](continuation-checkpoints.csv) preserve original-start
FCEUX evidence for the repaired 1-2 route and two raised-pipe candidates.
The repaired route enters its pipe at 3772, reaches playable 4-1 at 3981, and
finishes at the calibrated displayed frame 17868. Frames 17867–17869 were viewed
to confirm the endpoint. The pipe-top candidate gains one pixel at 16183 but
reaches the next room at the unchanged 16354. Avoiding the second ejection gains
0.9375 pixel at 16164, then loses that lead by 16174.

Rebuild this compact evidence with `python3 experiments/E017-acceleration-physics/verification/continuation_archive.py`.
The ignored original traces are hash-pinned in the report; reproduction requires
the local ROM and pinned emulator listed in the toolchain.

## Planning timing observation

[Planning timing](planning-timing.json) and [selected frames](planning-timing-checkpoints.csv)
record an original-start section replay of the existing retimed nine-frame movie.
No new candidate inputs were searched. The measured timer load misses the useful
prior tick; four additional local frames are a conditional next-test target,
not an achieved improvement. Rebuild with `python3 experiments/E017-acceleration-physics/verification/planning_timing_archive.py`.
