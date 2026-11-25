# R000 — HappyLee's published NTSC warps baseline

**Published reference, adopted by this project on 2026-11-25.** This is not a new
project improvement. HappyLee's [TASVideos #1715M](https://tasvideos.org/1715M),
published 2011-01-06, provides the starting benchmark: **17,868 published timing
frames / 4:57.310 TAS timing** (4:54.032 RTA timing).

The route is 1-1 → 1-2 → 4-1 → 4-2 → 8-1 → 8-2 → 8-3 → 8-4. Read the
[author's notes](https://tasvideos.org/2964S) and the project's
[trick reference](../../docs/WR_TRICKS.md) for the setup and payoff of its main
techniques.

## Contents and provenance

- [manifest.json](manifest.json) records the source, checksums, published score,
  and local verification status.
- [validation.md](validation.md) documents the completed local replays and what
  remains uncalibrated.
- [toolchain.json](toolchain.json) is an unchanged snapshot of the setup metadata
  at adoption. Paths inside that snapshot remain relative to the repository root.
- [artifacts.json](artifacts.json) records source-video links and checksums of
  local evidence. Referenced local files are ignored and absent from fresh clones.

The original unmodified input movie stays at
`movies/reference/happylee-smb-warps-1715M.fm2`, relative to the repository root.
It is an ignored third-party reference, not copied into this record's Git history.
Retrieve it through the publication's download link and verify the manifest's
SHA-256. HappyLee retains authorship; the project's MIT license does not relicense
the movie or game. The supplied matching ROM also remains local and ignored.

## Status at adoption

FCEUX 2.8.0 and nesl both replayed the input movie through the final ending.
**Exact timing-event calibration remains pending.** The observed ending checkpoint
at frame 18,757 is later than the published TAS timing endpoint and is not a score.
The graph uses the source's published 17,868-frame benchmark, clearly marked as a
reference.

This bundle is a frozen adoption snapshot. Record later calibration in the
timing-calibration experiment and link that evidence from future improvements;
do not silently rewrite this baseline's original evidence or status.
