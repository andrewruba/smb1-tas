# E058 — Offline inventory-event report

## Problem and hypothesis

R000 remains the17,868-frame reference. E051–E057 showed that an occupied-slot
count alone can select an unusable continuation: its enemies may be too far
behind, have been replaced, or occur after a failure. A frenzy timer reload can
also occur without activating an enemy. The proposed shared offline report in
`docs/HARNESS_REVIEW.md` should expose those distinctions before another search.

This is a tooling regression, not a controller search or a new game mechanism.
No input histories, emulator launches, frame advances, savestate changes or
instruction hooks are allowed. Read-only processing of existing saved evidence
and synthetic byte fixtures is the entire execution scope.

## Bounded inputs

Use the complete archived reports from these six directories, pinned before
regression execution in `definition.json`:

- E056 `retreat48-002`, `active-brake-001`, `stair-pass-001`: original-start
  FCEUX traces with633 observations each, frames1–32 and7300–7900.
- E043 `r000-001`: native diagnostic RAM at3981–6584. It is not upgraded to
  independent FCEUX verification by this report.
- E052 `failure-002` and `children-001`: completed V3 event-context regressions,
  including overlap between trace, milestone, context and terminal observations.

The tool may also support V2 through the same observation model, covered by
synthetic tests. Do not silently add new archived runs to this regression.
Generated full reports belong in ignored `local/experiments/E058/`; preserve
compact counts, selected events and hashes under this experiment. Full-RAM
identity is not complete-machine or controller-history equivalence.

## Required semantics

- Preserve complete movie identity, run/episode lineage, input-file hashes,
  source row references and exact sample coverage. Merge only identical RAM for
  the same episode/frame; reject conflicting duplicates and invalid hashes.
- Report consecutive inactive-to-active observations separately from retirement,
  active flag/ID changes, inactive descriptor changes and unknown intervals.
  These are observations, not proof of a particular initializer, object identity
  or absence of an unobserved erase/rebirth within one update.
- Separate timer increases and nonordinary drops from observed slot activation.
  Do not infer an attempted initialization from timer values alone.
- Retain slot position/fraction, direction, state, raw bounding-box bytes,
  relevant offscreen bytes and internal counter phase. Describe raw collision
  bytes without claiming they establish eligibility for every collision path.
- Preserve prospective destination bytes separately from loaded data-pointer
  bytes. Neither pair proves a new area initialization or unique room visit.
- Preserve failure signals and sparse gaps. A gap breaks observed continuity;
  do not manufacture exact transition frames or automatic candidate pruning.
- Never edit inputs or rescore first-hit milestones as timing gains.

## Acceptance cases

1. R0004611: timer reload with no new active Spiny. Stale inactive ID18 and
   changing inactive coordinates must not be reported as an active birth.
2. R0004653/4654 and5008/5009: separate item retirement/timer reset from the next
   observed Spiny activation.
3. E0567741: slot2 retires while slot3 remains active and its collision-related
   bytes change. Keep both events distinct.
4. E0567752 and7880: observed new active segments after recorded empty intervals.
5. E0567859 and7793: observed failure signals in the respective retreat/brake
   histories. The stair-pass history remains alive through7900.
6. V3: merge overlapping observation sources without dropping their references;
   retain failure-context lineage without attributing later failures to an
   earlier saved checkpoint.
7. Synthetic corruption and ambiguity cases: gaps, inactive stale IDs, nonzero
   descriptor changes, coincident events, different histories with equal RAM,
   destination-only changes, duplicate conflicts and altered file/movie hashes.

## Success and stopping rule

Success is deterministic offline output that reproduces the acceptance cases
and passes the shared Python test suite. It is not a measured TAS saving.
Unknown initializer, lifetime, collision cause and room-visit identity stay
unknown. Preserve implementation and regression findings in separate commits.
No record promotion or automatic expansion to new gameplay is authorized by
this definition; the ongoing user-authorized research goal remains active.
