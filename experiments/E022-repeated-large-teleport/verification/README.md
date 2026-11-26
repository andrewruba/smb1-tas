# E022 — Original-start verification

Pinned FCEUX 2.8.0, NTSC, original PPU, original verified PRG0 ROM. Each selected
FM2 begins with the original reset and replays all controller rows from the
start. Lua observers only read RAM/registers and take screenshots; no savestate
loads or game-state writes. Both opposite-direction pairs survive playback.

Run from the repository root with a fresh output directory:

```sh
python3 experiments/E022-repeated-large-teleport/verification/trace.py --movie experiments/E022-repeated-large-teleport/candidates/camera-step.fm2 --out local/experiments/E022/fceux-camera-step-NEW --start 7495 --end 8011
```

The same command verified `repeated-far.fm2` and `held-lr.fm2`. Exact commands,
movie/emulator/ROM/observer hashes, settings and screenshot hashes are in
[evidence/summary.json](evidence/summary.json). The first sandboxed launch
could not initialize SDL's display and did not verify a movie. The subsequent
display-enabled replay succeeded; the failed manifest is preserved separately.

All three logged windows cover 7495–8011, including the first large placement
at7499 and its correction at 7500. Their overlapping native frames 7500–8011
match every common recorded field:1536 frame comparisons total. Full-run timing
and the later inherited suffix are outside this verification.

The instruction hooks resolve against the byte-identical listing:
ScrollHandler `$AF93`, PlayerBGCollision `$DC64`, clamp `$B013`, vine offset
`$DEA1`, and vine exit `$DEBC`. Flag `$DE41` and axe `$DE0E` receive no calls
in the logged windows. Additional watches capture cached position-for-scroll
`$0755`, saved player scroll `$06FF`, platform scroll `$03A1`, and scroll amount
`$0775`. See compact [hooks](evidence/hooks.csv) and
[after-frame checkpoints](evidence/checkpoints.csv).

At7581 in `camera-step`, ScrollHandler enters with cached relative position 211,
saved movement 2 and camera 951. The clamp hook then sees camera 953 and scroll
amount 2 while Mario is still at 2954. Background collision subsequently sees
Mario at 953. This establishes the camera step and correction order directly,
not just a correlation between after-frame positions. At7554 in `repeated-far`,
the camera remains951 while correcting 7423 back to 951.

Check the retained evidence against local full traces without rewriting it:

```sh
python3 experiments/E022-repeated-large-teleport/verification/summarize.py
```

The initial `--write` mode creates evidence once and refuses an existing
directory. Full traces, logs, screenshots and runtime config stay ignored in
`local/experiments/E022/`; selected input movies and compact evidence are tracked.
