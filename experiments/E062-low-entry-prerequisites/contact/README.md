# Contact prerequisites — archived-state and source audit

This arm adds no controller history or emulator execution. It compares E060's
startup-adapted donor with retained R000 states and derives a conditional bound
for E061's ordinary first-fall approach. It makes no timing claim and does not
exclude other underfloor routes.

## Why the measured direct fall lacks the donor's entry state

For small Mario against the final stair's left face at X3296, the right-side
probe first overlaps at X3283, the right foot at3284, and the head at3288.
The following arithmetic assumes ordinary `PlayerCtrlRoutine` ordering,
pre-update X<3283, positive incoming speed at most40/16=2.5px/update, and
terminal downward movement4px/update until landing. It excludes an intervening
bounce, jump, head bonk, different geometry or other vertical reset.

`ChkMoveDir` at pinned `prg.asm:4400` writes MovingDir1 whenever horizontal
speed is positive, immediately before background checks. Thus the first
invalid-foot contact uses the rightward correction: it subtracts1px and zeros
speed. This matters: `ImpedePlayerMove` would skip correction for MovingDir2
with positive speed, but that combination is not preserved by this ordinary
update order. A stale MovingDir2 at zero speed cannot also supply the forward
2.5px crossing.

Consequently the first corrected X is strictly below3284.5. At fall speed4,
the invalid Y residues5–15 permit at most three contact updates before the
next landing window. Even granting each of the two remaining updates a full
+1px correction, ignoring the negative drift needed to select MovingDir2,
X remains below3286.5. The head still cannot reach3288. A first valid landing
at Y192–196 supplies none of these preceding corrections. This is a bound on
the stated first-contact conditions, not on arbitrary later controller play.

The retained R000 island landing also cannot launch a fast first contact:
its speed is zero after collision, and the fresh jump at12318 begins with
raw speed1. `X_Physics` selects the walking air cap24 while cached speed is
below25. At that cap the same first-correction bound is X<3283.5, short of
retained right-foot overlap. Changing A duration alone does not change this
horizontal prerequisite.

## The donor supplies a slower correction window

E060's donor is an attributed movie with a fixed startup adaptation, replayed
from the original start in pinned FCEUX. These are observed completed-frame
states; the collision-path explanation uses the pinned source.

| Frame | X | Y | Raw X speed | Moving direction | State |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4060 | 2468.3125 | 207 | 24 | 1 | 1 |
| 4069 | 2468.3125 | 188 | 255 | 2 | 1 |
| 4070 | 2469.25 | 187 | 0 | 2 | 1 |
| 4074 | 2473.25 | 190 | 0 | 2 | 1 |
| 4075 | 2472.25 | 192 | 0 | 2 | 0 |
| 4076 | 2473.25 | 188 | 0 | 2 | 1 |
| 4087 | 2479.3125 | 192 | 1 | 1 | 0 |

The five slow invalid-foot samples4070–4074 have Y187,187,188,189,190.
They move Mario far enough that the subsequent landing at2472.25 already
overlaps the head probe's threshold2472. Fresh A edges4076/4080/4084 then
immediately bonk, producing short correction cycles. The ordinary fall's
three-sample maximum does not reproduce this precursor.

## The isolated island and plain floor

Retained E025 terrain gives the isolated island X3248–3263 solid stair tiles
at Y128–192 and floor at208/224. The preceding gap is3232–3247; the following
gap is3264–3295. The final stair begins3296.

R00012317 is a one-frame grounded flag after losing overlap with the island's
right edge. Frame12316 is X3262.25/Y188. The next leftward motion, reconstructed
from cached speed21 and the source, reaches3260.9375/Y192; the left foot at3263
lands, then left-side correction adds1px. The observed result is3261.9375,
speed0, MovingDir2, collision bits253. Its left foot is now at3264 and its
head at3269, both beyond the island. The following original input jumps.
These selected R000 samples come from E061's native baseline, not a new
independent FCEUX verification.

For a plain floor without a row192 ceiling, a shallow Y192 landing alone
does not explain forward entry. Negative speed can avoid the right-side
ejection while consuming overlap; at zero or positive speed that ejection
returns. Grounded neutral input still applies friction, unlike airborne
neutral in the donor. A normal unbonked jump rises above Y176 and encounters
the upper floor on descent. These are source-based obstacles to the proposed
repair, not evidence that every alternative interaction is impossible.

## Reproduce the audit

```sh
python3 experiments/E062-low-entry-prerequisites/contact/check.py
```

The checker only reads existing files. It verifies twelve archive/source
hashes, all38 selected donor4060–4088 and native R00012310–12318 states, the
retained terrain, decisive source branches, and the conditional arithmetic.
`evidence.json` stores explicitly indexed raw RAM bytes, decoded values and a
SHA-256 of each complete2KiB snapshot. These compact byte selections are not
complete savestates. The original ignored archives are required for checking.

Source revision: `1cc3c92cbbe8cda44903657f3da332688e806a89`, whose assembled
output matches the project's pinned ROM. Relevant anchors are `ChkMoveDir`4400,
`OnGroundStateSub`4735, `X_Physics`4991, `HeadChk`11149,
`DoFootCheck`11180, `ImpedePlayerMove`11547 and probe tables12295.
