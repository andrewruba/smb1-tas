# Failed P1-transplant calibration — independent read-only check

The E051 run completed from clean commit19b46696c42397253b1f2351ef60216e368130bd, with2 logical episodes,1 replay control,11,238 emulated updates and2,419 full-RAM comparison frames. All8 output hashes and both complete candidate hashes match `run.json`.

The changed movie SHA256 is `5d575fd59bf7ecac45700c6eb32947912689d563ded445fbb67381188e10e4f6`. It first reaches engine11 at4292 and does not establish the high-stair checkpoint. There is no captured RAM at4292, so the exact killer and first gameplay divergence are **unknown**.

The ten captured initial frames3981–3990 were independently paired with original donor5136–5145. All25 selected player/physics/input/camera fields agree on every row:250 matches. Full RAM is not identical: the row difference counts are35,41,41,43,34,28,28,31,34,40, and FrameCounter stays12 higher. The exact byte-field map is in `results.json`; `first-ten-pairs.csv` preserves the result. These initial matches do not prove that later donor geometry, enemy phases or inputs transfer.

`donor-equivalent-context.csv` contains historical donor5442–5452 only. Donor5447 is the movie-time counterpart of native4292, not evidence of what the failed native candidate was doing then. No causal conclusion follows without a new recorded replay, which this review does not request or run.

The safest next fixture uses the complete attributed original donor movie in canonical FCEUX, preserving its verified original-start history through the actual staircase frame7469. A separate frozen finite family can then insert a neutral wait and shift the donor continuation; it must compare the pre-edit fullRAM with the existing donor capture, observe actual slot occupancy/egg landings and preserve failed outcomes. Such a fixture is diagnostic, not a timing candidate. No native transplant repair or RAM/state injection is proposed.
