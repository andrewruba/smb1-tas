# R### — Improvement title

This is a template, not a verified result. Fill every `TODO`, add the complete `movie.fm2`, and complete validation before promoting the bundle into `records/`.

## What improved

- Parent record: TODO
- Originating experiments: TODO
- Author/contributors: TODO
- Local verification status: TODO
- External publication status: TODO — separate from local verification.
- Verified saving versus parent: TODO frames under the same finish convention.

Explain the new save in plain language: what changed, how the setup works, why the payoff occurs, and which later transitions were checked. Distinguish local savings from complete-run improvement.

## Reproduce and inspect

- Canonical full input sequence: `movie.fm2`.
- Identity, timing, and environment: [manifest.json](manifest.json).
- Exact commands, observations, and timing evidence: [validation.md](validation.md).
- Videos/screenshots/log references: [artifacts.json](artifacts.json).

Search code lives in the originating experiment; pin its source commit. Explain any remaining limits or independent verification still pending.

Populate artifact items with `kind`, a bundle-relative `path` or external `url`, `sha256`, and `description`. Mark local-only files explicitly. Leave `items` empty until actual evidence exists.

After promotion, preserve the canonical movie, measured timing, parent, and original validation/toolchain. Add later improvements as new records with an explicit parent. Append later evidence or media in documented commits; update external publication status only with a cited decision. Retain the original evidence and regenerate progress after metadata changes.
