# E008 — 4-2 top route and camera setup

**Partial local gain, no run-time improvement.** The reconstructed top route
enters the source pipe four frames earlier than R000. Retuning its final braking
makes that **seven frames earlier**, preserving the correct wrong warp. FCEUX
confirms warp-area readiness at **7240 instead of 7247**, but 8-1 still begins at
**7933** and the full displayed finish still occurs at **17868**.

This is useful partial progress toward a boundary, not a new record. Even moving
the entire warp-zone continuation seven frames earlier leaves 8-1 readiness
unchanged. The exact additional saving needed to cross that boundary has not
been calibrated here; HappyLee's historical two-frame claim does not establish
the remaining margin for our reconstructed route.

## Hypothesis and starting state

Parent R000; [E006 lead 2](../E006-baseline-profile/HYPOTHESES.md): reconstruct
the faster top-brick route, then combine its local advantage with camera offset,
fractional position and final pipe braking. Avoid judging the clip by X alone.
The plan at commit `d7c35d8` allowed at most 6000 explicit trial entries. We ran
**3839 entries**, including ten no-op trials, plus ten separate baseline
observations. There were **3442 distinct exported movie hashes**, so entries are
not all unique strategies.

The route source is [SMBistic's tied submission #7110](https://tasvideos.org/7110S),
whose notes identify its 4-2 top clip. It was cancelled as a tie, not published as
an improvement. The downloaded input file is `SuperMarioBros-LightSpike.fm2`,
SHA-256 `51c8d2f9e3bf868787f3a9ecbec8211390c0f43fe7bcc7e851241d2561772384`.
[Source attribution and derivative hashes](source.json) preserve provenance.
Original third-party assets remain local and separate from our MIT code.

Only controller-1 rows **6585–7175** were transplanted onto R000. Its original
header, reset/startup, preceding inputs, controller 2, and following inputs were
preserved. We tested five alignments (-2 through +2 source rows); only zero shift
reached 8-1 by the horizon. We do not claim the downloaded whole reference movie
has been independently validated on our setup.

## Measured result

All frame numbers are after-frame counters, consistent with FM2 rows consumed.

| Candidate | Source pipe entry | Warp-area ready | Final warp pipe | 8-1 ready | Full displayed finish |
| --- | ---: | ---: | ---: | ---: | ---: |
| R000 | 7172 | 7247 | 7723 | 7933 | 17868 |
| Top-route transplant, original later inputs | 7168 | 7243 | 7723 | 7933 | Not measured |
| Top route plus final braking | **7165** | **7240** | 7723 | **7933** | **17868, FCEUX** |
| Same setup, warp-zone inputs seven frames earlier | 7165 | 7240 | **7716** | **7933** | Not measured |

The full FCEUX replay also matches underwater readiness **16719**, internal axe
trigger **17867**, and ending completion **18757**. [Validation](validation.json)
contains the original measurement, hashes, settings and checked checkpoints;
[checkpoints.csv](checkpoints.csv) preserves selected rows of that trace.

### Why the final braking change works locally

The transplanted top route used L+B at 7151–7158, LR+B at 7159, then Down+B at
7168–7169. The selected variant starts that L brake at **7154**, keeps LR+B at
7159, and presses Down+B at **7165–7166**. Other input in 7147–7176 is B-only.
Later braking preserves more approach speed while still reaching a frame with
zero integer displacement at the pipe.

At entry, X is **1348.9375**, camera **1216**, raw speed **14**, and saved integer
scroll is zero in the headless trace. FCEUX independently confirms camera 1216
and destination `$2F`/entrance 0 remain intact through frames 7165–7213. The
[verified source](../../docs/GAME_CODE.md) explains why that matters: entry keeps
calling scrolling, and another camera pixel would make the later destination
command eligible. The source does not prove all other states invalid.

### Earlier contact states were also tested

The reconstructed top clip has zero stored speed at 6790–6800, compared with
R000's 6785–6803. An earlier-setup grid varied jump start/hold, backward steering,
late L tap, and exit jump. Six non-anchor variants retained full speed and at
least 132 pixels of camera-relative X at 6843.

The fastest retained state is **1.6875 pixels ahead** of the reconstructed top
route at 6843: X556.5 versus554.8125, camera-relative X132.5. It uses late L at
6791–6792 and exit jump6799. This is a state observation, not a frame saving.
Its original and ±1-frame-shifted later paths failed to reach the warp area by
7300. A further 771 late-pipe variants could not repair the earlier route
failure; the unretimed trace eventually resets the area at 7285. Keep the
[candidate](candidates/faster-contact-state.fm2) for a future redesigned middle
route, rather than declare that state useless or count its X lead as progress.

## Finite bounds and controls

| Batch | Explicit entries | Branch → horizon | Bounds / outcome |
| --- | ---: | --- | --- |
| Route reconstruction | 6 | 6584 → 8000 | No-op plus source shifts -2…+2; zero shift succeeds, 8-1 ties. |
| Final pipe grid | 771 | 7140 → 7300 | Brake 7148…7154; LR 7156…7162; Down 7162…7169; two neutral masks; require LR before Down. Best warp-ready 7240. |
| Top-route continuation | 9 | 7238 → 8000 | Warp-zone suffix 1…8 frames earlier; offsets 1…4 tie 8-1, larger offsets fail. |
| Best-route continuation | 9 | 7238 → 8000 | Same suffix shifts; offsets 1…7 tie 8-1, offset 8 fails. |
| Initial contact grid | 1127 | 6768 → 6843 | 1125 parameter tuples plus two no-ops, split into two batches; withheld Right on final held-A recovery frames. No changed case retained 132-pixel offset with speed 40. |
| Reference-anchored contact grid | 1127 | 6768 → 6843 | Same tuples, restoring Right after backward hold; exact source anchor asserted. Six changed useful-offset states retained. |
| Contact continuation | 19 | 6768 → 7300 | Six states × suffix shifts -1/0/+1, plus no-op; one arrives 7241, none beats 7240. |
| Faster-contact late pipe grid | 771 | 7140 → 7300 | Repeat final pipe grid on fastest contact state; no warp target. |

Contact tuples: jump 6772…6776, A hold 9/11/13, backward hold 6/8/10 starting two
frames after jump, L tap 6788…6792 for two frames, exit jump 6798…6802. The initial
generator omitted Right at the end of the held-A recovery, so it was not an
exact reconstruction. We retained that actual input arm, corrected the generator
with an exact reference assertion, and reran the complete grid. Both arms count
toward the total; neither was silently discarded.

Every completed batch passed the harness's restored-baseline check; all no-op
RAM hashes matched their corresponding baselines. [screening.json](screening.json)
records config/movie/ROM/runner/driver/worker hashes, horizon, outcome counts and
source provenance. A dirty source tree reflects concurrent experiments; exact
input/config and tool hashes identify these runs.

## Reproduce and limitations

[REPRODUCE.md](REPRODUCE.md) lists the commands and selected-movie dependencies.
`generate.py`, `sweep.py`, `clip_sweep.py` and `continue_clip.py` only generate
experiment configs. `inspect.py`/`inspect.lua` are read-only experiment-specific
traces needed for camera/scroll/contact metrics the shared harness does not log.
No shared harness, timing tool, emulator, or ROM was changed.

The full trial dumps and traces live under ignored `local/experiments/E008/`.
Selected movies and compact evidence are committed. The retained retimed and
faster-contact variants have not been full-run verified; only the seven-frame
local candidate has the FCEUX verification above. Future work should preserve
this partial gain while testing a better middle route or enough additional local
saving to cross the actual downstream boundary.
