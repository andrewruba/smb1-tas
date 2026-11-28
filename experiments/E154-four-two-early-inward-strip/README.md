# E154 · Turn inward from the earlier 4-2 brick side contact

R000 finishes in 17,868 displayed frames. The closest
verified 4-2 route enters the correct source pipe on 7161
and playable 8-1 on 7933. A correct entry by 7160 may put
the World 8 pipe on 7710 and playable 8-1 on 7912. Measure
both actual transitions and the full finish for a qualifying route.

## Earlier stop with the right foot still inside

E151's saved route stops at X856.9375/Y118 on 6941, with
camera 745 and still moving right. Left+B on 6942 turns
the first invalid-foot response east. B alone preserves that
direction until the last eastward side response on 6949.
The fastest saved camera hold reaches X876.6875 on 6964,
5/16 pixel short of 132 integer pixels of separation.

The faster unbraked approach should reach the side at
X853.0625 before correction on 6938 and X852.0625 afterward.
That plants the right foot at the start of the X864 strip.
In the 11-update A family, the side is clear on 6939–6940
and the first descending foot check follows on 6941. With an
appropriately phased small Left input, the foot could still
sample the strip on that update while Mario moves left. In
`DoFootCheck` and `ImpedePlayerMove`, this changes the first
downward response to an eastward correction and refreshes
the 16-update camera hold. Measure whether the earlier and
more western starting position actually improves separation
while retaining enough progress to continue in time.

## Bounded test

Replay the original-start E130 `fast-descent.fm2` through
6921 at X810.5625/Y176 and raw speed 40. Run right and jump
on 6925, holding A for 10, 11 or 12 updates. Use no grounded
preparation or one Left+B on 6922, 6923 or 6924. Use no air
coast or one B-only update on 6926–6936, retaining A as
scheduled. On 6939, 6940 or 6941 press Left+B once and use
B alone on the other updates from 6939 until the Right+B
restart on 6949 or 6950. Use the E151 floor boost of
Left+Right+B on 6961–6964 and Right+B otherwise. Preserve
controller 2 and original movie commands.

Evaluate 864 changed histories and one parent comparison
through 6982. Observe first contact, inward movement, the
last camera hold and whether Mario reaches 132 pixels of
integer separation at a live running position. The optimistic
ordinary continuation needs X911.625 on 6982. If the two
conditions coincide, test the next gap and actual pipe entry
in a separately defined stage. Exhaustive data stay in
ignored `local/experiments/E154/`.

```sh
python3 experiments/E154-four-two-early-inward-strip/entry.py
```
