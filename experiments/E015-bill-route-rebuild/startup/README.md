# 8-2 startup input beam

An experiment-local heuristic beam explores all16 horizontal/A/B masks per
retained state for frames10980–11032. Width192, at most6 per physics bucket,
score X+3*speed_in_pixels_per_frame. Full savestates are restored per action;
RAM-identical states are merged heuristically. No claim of exhaustive optimality.
153,472 adaptive state expansions tied baseline X130.5625 at11032; no earlier
position was retained at the horizon. Full controls repeat baseline final RAM.
This search is distinct from explicit shared-harness grid entries and changes
no reusable harness files. Source/provenance is local/E015/startup-beam-001/search.json.
A separate speed-beam worker applies this approach to the earlier slowdown and
protects the baseline path at each layer.

Reproduce: `python3 experiments/E015-bill-route-rebuild/startup/search.py --out local/experiments/E015/startup-beam-NEW`.
