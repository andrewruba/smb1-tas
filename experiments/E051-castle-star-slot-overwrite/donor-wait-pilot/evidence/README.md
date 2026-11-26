# E051 fixed donor waits — independent review

The three changed histories reach **five occupied normal enemy slots at7624**, but all die at7697 before EndFrenzy, pole-flag creation or castle-star creation. This establishes the slot-inventory prerequisite at the waiting position. It does **not** demonstrate replacing the pole flag, executing NoFPObj or improving a section time.

This review includes exactly waits **0/384/512/640**, completed from clean commit `bd110e953efbad8ec7c659601f9e8266d068e5c1`. It excludes the separately defined jump-avoidance pilot. No emulator or new input history was run by this review.

## Controls and provenance

The offline checker independently verifies all17 frozen definition pins, each run/start/output hash chain, all four complete movies, recorded original-start commands and source provenance. Each changed movie is exactly the attributed Mars608/HappyLee donor with its declared neutral rows inserted after7469; every original row and header is retained. There are four distinct movie hashes, including the unchanged control.

The callback sequence proves **9,400 completed updates per run**, totaling **37,600**, with9,401 Lua yields per run. Trace owners agree with the completed-frame callbacks. The four runs contain **8,532 full2048-byte RAM samples**. The unchanged control matches all2,133 historical samples; each changed run matches202 historical prefix samples through7469. Total independent historical comparison: **2,739 complete RAM pairs /5,609,472 byte comparisons**.

FCEUX expands `fceux.cfg` on exit, so its final file hash differs from the pinned initial three-line configuration. The checker separately verifies the exact initial-content hash, immutable launch manifest, CLI NTSC/old-PPU options, final relevant config values and unchanged Qt config. This is not reported as an unchanged final config file.

## Actual original-life outcomes

| Inserted wait | First five normal slots | First death | EndFrenzy / pole / castle star before death | Correct4-2 control |
| ---: | ---: | ---: | --- | ---: |
|0|none during the4-1 ending|none|7486 /7510 /7574|8642|
|384|7624|7697|none|not reached through9400|
|512|7624|7697|none|not reached through9400|
|640|7624|7697|none|not reached through9400|

The unchanged control grabs the flag at7585, enters engine5 at7646 and starts StarTask2 at7647, matching the existing donor. It does not replace the pole object with the star.

All changed paths stop at **X3426.4375/Y64/camera3188**. Slot2's next egg appears7496 atX3501. At7624 the fifth normal slot is filled by a new slot4 Spiny egg atX3434.5/Y32; the other occupants are Spiny0X3248/Y184, Lakitu1X3434.6875/Y40, Spiny2X3485.5/Y184 and Spiny3X3237.5/Y184. The two left-floor Spinies reverse near7626; this is not vertical stacking.

Slot4 lands on the stair at7682, X3434/Y56. It reaches X3427/Y64 as Mario enters death engine11 at7697. These are after-frame observations; this pilot has no executed injury-call hook, so the review does not claim a separately verified call-site identity. Five occupied slots were never carried to an actual castle allocation in the original life.

After death, all three histories resume control at8102 from the4-1 checkpoint, X1576/Y176 with one fewer life. Five-slot states appear again at8358 in that later attempt. They are recorded separately and are not counted as additional successes at the ending. The later shifted donor inputs do not reach4-2 by9400.

## Partial observational identity

All three changed runs have identical recorded full RAM for frames1–32 and7300–7853: **586 sampled states**, including every one of the384 modified frames7470–7853. Their first-life five-slot state and death occur before their inputs diverge.

Wait384 first differs from both longer waits at7854, when its original donor suffix resumes. Wait512 andwait640 remain identical in sampled RAM through7981 and first differ at7982:714 common sampled states across the two recorded windows. These comparisons concern the observed2048-byte RAM only. They do not assert full-emulator-state equivalence, prune candidates, merge histories or certify any later continuation.

## Reproduction

Run `python3 local/experiments/E051/wait-pilot-review/check.py` to verify and compare the saved compact outputs without writing files or starting an emulator. `--write` regenerates only this local review's `summary.json`, `events.csv` and `checkpoints.csv`.

`summary.json` contains the45 input hashes and exact per-run results. `events.csv` separates original-life events from post-death attempts. `checkpoints.csv` preserves selected decoded states with raw/signed speeds and correctly decoded X fractions. The initial calibration failure remains a separate experiment artifact; the separate jump-avoidance family is outside this report.
