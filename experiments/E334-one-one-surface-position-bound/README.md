# E334 · Find the fastest 1-1 bonus-pipe departure to a sixteenth

R000 starts playable 1-2 on **2486** and finishes at the displayed axe
on **17,868**. The closest verified flag endings, including E331, reach
X3266.75 on 1413, a quarter pixel short of the X3267 castle probe. The
six-tick timer writes on 1817. The preceding playable 1-2 boundary is
**2465** and needs the ordinary timer write by **1816**.
[E331 flag result](../E331-one-one-coast-flag-approach/README.md) ·
[Ending clock](../E054-route-prerequisite-audit/ending-clock/README.md)

## Starting state and hypothesis

Start from power-on with the stock [R000 movie](../../movies/reference/happylee-smb-warps-1715M.fm2),
SHA-256 `66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
Preserve its input and command rows through 1048. Mario has just
returned to the surface at X2616/Y144, grounded on the bonus-pipe
top, facing right, with raw/cache and horizontal force zero and
downward force 40. Use the pinned Japan/USA PRG0 NES ROM and the
cores listed in [toolchain.json](../../toolchain.json).

E157's exact last-contact screen tied X2669.0625 on 1086 from one
observed frame-1069 state. E171's two whole-departure beams also tied
that position. E216 checked exact motion from 1048 with a pruning
gate of X2669.5625 to test a specific flag-base foot repair. Its
completed result leaves the seven intermediate positions from
**X2669.125 to X2669.5** open. E295 and E331 start their late
steering with Mario already at X3134.0625 and raw/cache 40 on 1272.
If another early hop or lip step produces a genuine running lead,
the retained stair arcs may bring that lead to a different absolute
X before the flag-base contact. Staying at running cap preserves an
upstream X gain on each clear update. A different foot overlap or
flag snap fraction is a hypothesis until measured in a continuation.
[E157](../E157-one-one-bonus-pipe-runoff/README.md) ·
[E171](../E171-one-one-surface-input-screen/README.md) ·
[E216](../E216-one-one-bonus-first-hop/README.md)

The verified `GetXPhy2` path doubles friction if Mario's facing and
moving direction differ. `OnGroundStateSub` can set a new facing
at the lip, and `CheckForJumping` selects the jump class from cached
speed. `ImpedePlayerMove` grants an eastward correction only at
nonpositive horizontal speed and clears that speed, so the optimistic
travel bound used in E216 can grant either capped acceleration or a
one-pixel correction with a stop. This experiment changes the entire
pipe departure while retaining that source-checked motion and bound.
[Movement reference](../../docs/ACCELERATION.md) ·
[Verified source](../../docs/GAME_CODE.md)

## Bounded comparison

1. Reuse E216's dependency hashes, E025 visit-4 geometry and 114
   saved original-start E157/E171 control updates. Require exact
   agreement on all control movement fields and game engine state.
   From 1049 through 1086, compare every effective direction/A/B
   class of the E127 model, with the grounded Down filter and
   simultaneous directions. Use exact pose deduplication. Prune only
   if the E216 optimistic travel bound cannot reach X2669.125 by
   1086. Enumerate without a required terminal Y or speed, then
   report every terminal X and the corresponding raw/cache speed
   and grounded status. Stop at 24 million modeled advances or one
   million live poses, and flag any incomplete layer or path that
   first encounters terrain beyond the E216 corridor. Keep up to
   eight distinct terminal witnesses for native checks. Rank them by
   greater X, then higher raw/cache, grounded Y176 and distinct
   facing and force, breaking ties by input bytes. A completed zero
   frontier closes the remaining subpixel interval within this
   measured pipe-departure model.
2. If a modeled lead exists, replay its exact controller choices
   from the stock prefix and compare the frame-1086 movement tuple
   in native V2. For each of the eight witnesses at most, try the
   original post-1086 inputs of E258 `leading-contact.fm2`, E295
   `right-facing-y150-contact.fm2`, and E331
   `right-facing-y150-contact.fm2`. Use those inputs on 1087–1289
   and R000 after 1289. Include the three donors as controls from the
   common R000 prefix through 1048. Run through 1290 with the automatic
   stock and restored controls, at most 27 changed histories and
   8,500 native advances. Compare 1086, 1172, 1217, 1272, 1278 and
   the flag. Keep both controller ports and all command rows.
3. If a changed prefix produces an actual direct grab or reaches
   1278 at a new X ahead of the matching donor with raw/cache 38–40,
   retain the actual contact and screen the new measured 1278 roots
   with E127/E167 through 1289. Compare all supported contact masks
   with the checked terrain and vertical cut. Limit the contact arm to
   12 million advances and 750,000 live poses, reporting incomplete
   coverage. Replay up to three strongest distinct contact classes
   and a stock repeat through 2520 with at most 9,880 native advances.
   Measure the actual castle collision, task 2, timer write and
   playable 1-2. At clock 370 the ordinary ending needs task 2 by
   1413, or by 1414 at clock 369. Pin the strongest retained timing
   witness from power-on through 2520 in FCEUX after coordinating the
   replay lane. An actual earlier playable split earns a retimed
   suffix and independent verification of the E001 displayed axe
   and ending. Report a measured local gain separately from full timing.

| Continuation | Movie SHA-256 |
| --- | --- |
| [E258](../E258-one-one-right-facing-stairs/candidates/leading-contact.fm2) | `95eafc3e41a7ba13d5d6c1b3877188ae5cebdfa6b1130cf96963412d541d1b1d` |
| [E295](../E295-one-one-y150-coast-phases/candidates/right-facing-y150-contact.fm2) | `cac0666f6193102ee8728117fc04a9bec177cfb9d4192c68b519f007cb681173` |
| [E331](../E331-one-one-coast-flag-approach/candidates/right-facing-y150-contact.fm2) | `fac1f52177f34847af3f0ffe17eec554d157e9e2e82bd8ac19a9ca4e309dd49b` |

## Results

The model reproduced all 114 saved control updates. It completed
3,678,284 input advances, with a peak of 55,907 distinct poses on frame
1055. Four viable poses remained on 1077. Every continuation of those
poses fell below the travel bound on 1078. The comparison finished
within both resource caps and stayed inside the checked terrain.

Within this movement model and the measured frame-1048 start, no
controller input reaches X2669.125 on 1086. The measured E090 endpoint
at X2669.0625 therefore remains the maximum at the game's 1/16-pixel
resolution. This resolves the gap left by E216 for this departure.
The surface-carry phase had no qualifying input. No new emulator
playback, playable split or full-run timing was measured.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E334-one-one-surface-position-bound/departure.py check
python3 -B experiments/E334-one-one-surface-position-bound/departure.py model \
  | diff -u experiments/E334-one-one-surface-position-bound/evidence.json -
```

The original model output stays under `local/experiments/E334/`.
