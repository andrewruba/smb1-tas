# Fixed historical observer regression

Parent R000; completed research parents E051 and E045. This is a tooling
measurement, not a new time-saving hypothesis or input search. Test whether V3
recovers bounded failure/milestone context while preserving V2 histories,
restoration behavior and all earlier observations.

1. `failure.json` copies the frozen E051 staircase calibration exactly except
   schema3 and event-context settings: branch3981, horizon6400, automatic R000
   baseline and the one already-retained donor-input transplant. Reconstruct
   the complete failed movie byte-for-byte. Expected first death4292, new full
   RAM context4284–4300. Retain all three existing diagnostic milestones; five
   occupied slots after the death must carry the after-failure label.
2. `children.json` retains only E045's hold-5 root and recovery children
   jump-16087-h6 and jump-16090-h6. It otherwise retains E045's configuration,
   references and windows; branch16036, horizon16420, checkpoint16085. The
   former child fails16089; the latter reaches the correct room16354 (a tie).
   This exercises checkpoint restoration, inherited inputs, overlapping
   windows and independent exact-child replay, with no new controller history.

Both use before8/after8 and select first failure plus every declared milestone.
The first run has2 episodes/1 control/11,238 updates/2,419 comparison frames/
max136 context snapshots. The second has4 episodes/3 controls/18,626 updates/
1,054 comparison frames/max340 context snapshots. Aggregate:6 episodes,
4 controls,29,864 updates,3,473 comparisons,max476 new context snapshots.
Root replay is original movie prefix in pinned native nesl. The original ROM,
movies, helpers, new worker/context module and archived runs are hash-pinned in
`definition.json`. Input masks, including opposite directions, are unchanged;
P2, commands and complete movie tails remain intact. Full-machine savestates
are used for restoration; RAM equality is only a diagnostic.

Acceptance: original exports, all shared episode/milestone/trace fields and
counters match retained V2 evidence. Verify exact context union, clipped final
windows, overlap references, original-history failure labels and full RAM/input
rows. Unit fixtures already cover final-frame and missed-event behavior. Keep
bulk output in local/experiments/E052/failure-001 and children-001; retain compact
checks/results and a small decoded failure window. No timing promotion is
possible from this observer regression. A changed input or new horizon would
require a new definition; these runs authorize no repair of the failed setup.
