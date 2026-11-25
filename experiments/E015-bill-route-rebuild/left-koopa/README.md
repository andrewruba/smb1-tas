# Later first-Koopa demotion

The R000 edit A12038 held three frames, with the old Left removed, demotes the
first Koopa at12061 and sends it left. The prior A12038 one-frame setup lands
two frames early instead. This arm keeps the different enemy history and
repairs both following jumps before judging its final-cannon usefulness.

Before execution:3 batches of560 variations plus one no-op each; first jump
12105–12107, holds7–19 by2; second jump12142–12160 by2, holds4/8/12/16; old
steering or continuous Right+B. Branch12100; horizon12280; retain old12168 jump.
The generator defines all edits, and the committed seed removes any dependency
on ignored search output. Reproduce from the repository root with fresh paths:

```sh
python3 experiments/E015-bill-route-rebuild/left-koopa/generate.py --part 0 --out local/experiments/E015/left-koopa-repro.json
python3 scripts/try_inputs.py --movie experiments/E015-bill-route-rebuild/left-koopa/candidates/later-koopa-demotion.fm2 --config local/experiments/E015/left-koopa-repro.json --out local/experiments/E015/left-koopa-repro
python3 experiments/E014-slot-release/observe.py --run local/experiments/E015/left-koopa-repro --out local/experiments/E015/left-koopa-repro-observed
```

Repeat for parts1 and2 with new output paths.

All 1,683 entries (1,555 distinct movies) completed, controls restored identical RAM, and all configs
reproduce their recorded hashes. No accepted rightward lower Bill and no final
paratroopa load were observed by12280. Some candidates fire left at12183,12188,
12195, or12233. Furthest endpoint is X3043.875; many runs fall or stall. Absence
of a death-event field is not a survival guarantee. These bounds do not prove
that the later-Koopa state cannot be repaired by another jump sequence.
