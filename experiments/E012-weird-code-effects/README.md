# E012 — Probe unusual input-driven code effects

## Hypothesis

Explore unrestricted input combinations against code paths that separate facing, motion, collision and camera state; quantify unusual effects without modifying game RAM or ROM.

Parent: R000; rationale: [E006](../E006-baseline-profile/HYPOTHESES.md).

## Bounds and objective

Choose documented collision/physics windows from baseline; up to4000 explicit probe trials plus targeted reproductions. Record effect size, mechanism and downstream consequence; weird behavior alone is not a timing gain.

Use the unchanged shared input harness and pinned baseline movie/ROM. Include a no-op control. Any custom observation scripts remain experiment-local and do not write game state. Score downstream arrival and ultimately the calibrated axe; local state changes are not record improvements. Preserve finite grid definitions and hashes.

## Results

Planned. No trials or improvement claim yet.
