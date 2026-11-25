# Validation — R###

**Verdict: pending.** This template is not evidence of successful playback or timing verification.

## Identity and environment

- Parent record and candidate movie SHA-256: TODO
- ROM checksum, emulator binary/version/core/settings: TODO
- Original-start conditions and reproducible command: TODO
- Search/tooling source commit: TODO

## Timing calibration

- Metric and exact finish-event definition: TODO
- Counter convention, reset handling, and start origin: TODO
- Calibration against the published baseline: TODO
- Evidence/report paths: TODO — paths in the manifest are relative to this bundle.

Input-file length and the late ending-screen checkpoint are not interchangeable with the calibrated finish event.

## Observed comparison

| Measurement | Parent | Candidate | Saving |
| --- | --- | --- | --- |
| Relevant next-section start | Unmeasured | Unmeasured | Unmeasured |
| Full-run finish under the calibrated metric | Unmeasured | Unmeasured | Unmeasured |

- Full replay from the original start in pinned FCEUX: TODO
- Intended route/destinations and successful completion: TODO
- Reproduction outcome and any remaining limits: TODO
- Optional secondary-emulator check, clearly identified: TODO

Include exact commands and concise observed output. Put large logs/videos in local or release storage and list their hashes/locations in `artifacts.json`. Set manifest validation fields only after the corresponding checks pass.
