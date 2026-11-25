# Verified complete route using the earlier landing

`../fast-continuation/candidates/fast-prefix-repaired.fm2` replays successfully
from the original start in pinned FCEUX. It reaches the correct8-3 ready state
at **13122** and completes the game at the calibrated **17868-frame** endpoint,
exactly tying R000. The two-frame earlier landing is therefore part of a viable
complete route, rather than merely a short-horizon setup. It is not a new record.

The early prefix carried28/256 extra horizontal-acceleration fraction. On12275,
the old Left input reduced R000's integer speed but not this candidate's speed.
The resulting0.8125-pixel lead missed the tiny landing at12317, so the original
12318 jump failed. Adding Right at12274 corrects that fraction at the speed cap;
the later landing and the complete original suffix work again.

The accepted rightward lower Bill remains12225; no earlier shot is claimed.
The independently recorded endpoints are axe/victory17867, displayed calibrated
finish17868, underwater-ready16719, and later ending18757. The17868 screenshot
was visually inspected. Screenshot/log artifacts remain ignored local files.

Evidence: `fast-repaired-validation.json`, `fast-repaired-checkpoints.csv`,
`fast-repaired-timing.json`, and `fast-repaired-timing-events.csv`. These pin the
movie, ROM, emulator, observer, timing worker, settings, trace and commands.
Run the unchanged E013 inspector and `scripts/measure_timing.py` on the movie
with fresh output paths to reproduce. Native repair search and exact input
bounds are documented in `../fast-continuation/README.md`.
