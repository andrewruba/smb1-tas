# Four final grounded-brake probes, before execution

The initial 28-entry pilot does not provide a passing first-landing distance
bound. That only rejects ordinary continuations starting at those measured
landings or endpoints; it does not reject changed steering earlier in the fall.
The full-speed edge family starts falling at 7628/7629, versus baseline 7634,
but then hits the right wall. The fall itself is a useful diagnostic phase,
not yet a timing gain or automatic permission for 256 return repairs.

Use the remaining 4 entries from the 32-entry initial roof allowance to test
the last grounded LR cap before the early drop. Existing `runoff-l7630` has
after 7627 X954.5625/Y32, grounded, speed 40, force28, facing1, collision255.
All three proposed movies exactly reproduce that movie's inputs through 7627,
so the proposed LR 7628 starts grounded. This is observed prefix evidence.

Source `prg.asm:4991–5052` selects the walking cap when grounded LR differs from
moving direction; `OnGroundStateSub`4735 onward updates facing from held
directions. `LRAir`4780 onward does not update airborne facing. The tested
baseline LR 7625 changes speed 40 to 24/facing 3; applying that mechanism at 7628
may preserve the earlier drop and allow a first airborne Left while facing 3.
Whether neutral 7629 actually produces that state remains an emulator question.
E018 tested LR 7623–7628 with Left 4–10 frames later; this supplement tests gaps1–3.
The original E025 full-speed family used Left without the preceding grounded LR.

Parent is the unchanged E017 retimed movie, SHA256
`d813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d`.
Branch after 7624 consumed frames; horizon 7665. Both previously completed
original-start native and FCEUX maps supply byte-identical 2 KiB RAM at that branch.
`supplement-plan.json` pins the diagnostic RAM hash, observed branch fields,
map provenance and the full parent identity. RAM alone is not a complete
emulator state; the unchanged harness restores full savestates.

Exactly 4 explicit entries:

1. One inherited no-op, unchanged parent movie.
2. Three variants: exact RB 7625–7627, LR 7628, then Left beginning 7629,7630 or7631.
   Use neutral between LR and Left when there is a gap. Hold Left through 7665.
   No A or other buttons are added. All later input, earlier prefix, reset and
   controller 2 remain inherited. Preserve simultaneous LR as written.

The complete correct 8-1 predicate remains configured, but the short horizon
scores actual contact/route states. Observe the 7628 before/after grounding,
speed cap and facing; actual fall frame; first airborne Left and facing; every
side collision; lower-route position and first genuine pipe-top landing.
For ordinary continuation from a real landing at(F,X), the necessary optimistic
screen is `X - 2.5*(7710-F) <= 812.9375`. Passing is not sufficient. Retain
prelanding states separately; later failure does not reject different prior
steering, and a new collision displacement requires its own comparison.

Any proposed 256-entry repair must still have a useful surviving setup and an
exact separately committed definition. If these four entries fail to produce
one, stop the initial roof pilot at 32 and report the specific limits. No beam
or further initial probes are authorized by this supplement.

After root reviews, commits and releases this exact definition:

```sh
python3 experiments/E025-next-route-tests/roof/supplement.py
python3 scripts/try_inputs.py --movie experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2 --config experiments/E025-next-route-tests/roof/supplement.json --out local/experiments/E025/roof-supplement-001
```

The completed pilot's unchanged read-only observer can replay these same
four movies to 7665. These observations are counted separately from new input
entries. All original 28-entry generator, config and map evidence remain intact.
