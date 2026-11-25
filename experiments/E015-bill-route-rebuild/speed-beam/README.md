# Coupled earlier jump input beam

Before execution: branch11916, horizon12030, all16 horizontal/A/B masks, width256,
maximum6 per physics bucket, score X+3*speed_in_pixels_per_frame. Preserve the
baseline path in every layer; retain distinct Y/facing/movement states. Use full
savestates per branch and baseline repeat-RAM control. Merge identical RAM only
as a heuristic, not proof of equivalent complete states or exhaustive optimality.
This experiment-local search attempts to replace the whole11917→11962→11981
sequence rather than only shift the old jumps. Adaptive expansion counts are
separate from explicit grid entries. No RAM/ROM writes or shared-harness changes.

First pass:372,096 expansions tied baseline X2616.4375 at12030.
Follow-up before execution: branch11913 instead, including the brief grounded
frame before the old11917jump; samewidth256/bucket6/score and horizon12030.
This makes the fresh11914jump available. Combined withstartup153,472 andfirst
pass372,096, the theoretical maximum for this117-frame follow-up stays below
the episode limit of1,000,000 adaptive expansions. `early.py`/`early.lua` retain
the exact separate worker used for this follow-up.

Earlier branch pass:364,064 expansions, bestX at12030still2616.4375. Bothpasses
reach a temporary7.375-pixel lead at11973, but pipecontact erases it by11980.
Final focusedpass beforeexecution: branch11958/end11984, width256, one node per
exact selectedphysics signature (Y,verticalspeed/fractions/force, horizontal
speed/force,facing,state,runningtimer). All16masks andbaselineprotection remain.
This testswhether the priorcoarseY buckets hid a narrow wall/ledge input state.
Atmost98,576 expansions; episodeadaptive total staysbelow1,000,000.

Focused pass result:85,008 expansions, tied baseline X2501.4375 at11984.
All four beams, including startup, total974,640 adaptive expansions. Their
controls replayed identical baseline RAM; no horizon-position improvement was
retained. `run-summary.json` pins configurations, sources, inputs, workers and
outputs; `layers.csv` preserves the speed frontier. The bounds and heuristic
pruning do not prove optimality. Reproduce each pass with its corresponding
`search.py`, `early.py`, or `pipe.py`, passing `--out` a fresh ignored directory.
