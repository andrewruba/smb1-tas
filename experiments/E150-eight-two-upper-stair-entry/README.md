# E150 · Reach the last 8-2 stair above the low landing

R000 starts playable 8-3 on 13122 and finishes in 17,868
displayed frames. The earlier comparable 8-3 start is
13101. A different setup needs the actual section change
and original-start finish verification.

E149's direct fall from Y96 approaches the tall X3296 stair
at Y192. The right side reaches its solid column at X3283.
From the last clear X3282.9375, retaining X3284 after the
one-pixel side response requires raw speed 33 or more. The
observed drop has already lost its running cache, so its
airborne cap is raw 24. A continuously rightward running
fall would reach the side well before Y192. The column is
solid from Y80 through Y224 in the observed map.

Test the earlier first contact while the running cache is
still high. If the frame reaches a solid foot too deep for
grounding, `DoFootCheck` uses the moving direction for the
one-pixel response. A subsequent Left input can turn an
invalid-foot response east once the right foot overlaps the
column. Preserve the resulting upper foothold and test X3288
for the head probe and X3294 for the left side probe. These
are intermediate game states. The lower route and ending
remain separate tests.

Start on 12338 from E149's pinned `inside-row.fm2` at
X3248.5625/Y96, raw 25. Use Right+B, with zero or one
B-only, Left+B or Left+Right+B update on 12339–12345.
Begin the contact input on 12351–12361. Compare one or four
Left+B updates, or one Left+B followed by three or seven
B-only updates. Resume Right+B afterward and include pure
running after each preparation. The 990 schedules and one
native control run through 12370. Preserve original commands
and controller 2. Record the actual side and foot response,
height, position and any resulting ground. Keep bulk data
under ignored `local/experiments/E150/`.

```sh
python3 experiments/E150-eight-two-upper-stair-entry/entry.py
```
