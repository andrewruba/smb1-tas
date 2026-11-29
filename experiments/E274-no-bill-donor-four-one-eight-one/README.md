# E274 · Trace two no-Bill castle-walk skips from the pinned donor

E272's archived full playback verifies the stock PRG0 controller input
adaptation of [Destroyer3886's submission](https://tasvideos.org/10643S).
Its 8-3 ending uses a Bill. Use the same complete replay to isolate
how this movie handles 4-1 and 8-1, where earlier work measured very
different routes using left-edge screen placement or an underfloor
Beetle. Reuse the pinned E272 observations and load zero new movies.

## Fixed comparison

Identify the comparable playable 4-1 and 8-1 intervals and their next
levels in both E272 and R000. Pin the input and both original-start
trace hashes. In 4-1 retain the first abnormal actor conversion, the
first low contacts, the late gap entry, the final underfloor jump and
the forced movement that starts task 2. In 8-1 identify the exact
ordinary actor at the final bounce, the relevant low collision and
both forced updates after attachment. Extract their before/after
position, signed motion, actor state, collision bits, clock, task and
playable elapsed cost. Validate hypotheses against the verified
`EnemyToBGCollisionDet`, `EnemyStomped`, `HandleClimbing` and
`PlayerEndLevel` branches. Treat actor identities and frame events as
observed and any direct transfer or budget as source arithmetic.

Compare this to E043's 4-1 screen-placement donor and E068's 8-1
underfloor Beetle. A position or timing difference is useful if it
changes the setup or accepted grab directions for a future stock
warps experiment. A full elapsed gain requires a distinct controller
movie from the R000 category and the calibrated displayed finish.
This survey only retains compact evidence for the original transitions.

## 4-1 uses a converted Spiny and an underfloor jump

On 7768 the Fire Mario donor bumps the block at X400/Y80. Its saved
metatile changes from `$C0` to zero, slot 0 changes from Spiny `$12`
to actor `$01` in stun state 2, and the score indicator stores X `$0F`.
The verified source explains the combination. `PlayerHeadCollision`
temporarily writes `$23` under the enemy. `EnemyToBGCollisionDet`
calls `SetupFloateyNumber`, which leaves the relative screen X in A.
`ChkToStunEnemies` accepts `$0F` for demotion and `Demote` stores its
low bit. The saved states support this instruction path without a
direct hook at the conversion branch.

The converted actor is first stomped at X530/Y212 on 7860. Mario's
first lower foothold is X1300.1875/Y192 on 9534. The same actor supplies
the final bounce on 13664, with Mario at X3052.125/Y197 and vertical
speed changing to −4. The bounce reaches the far lip of the last gap.
Foot responses move Mario right from X3064.4375/Y181 on 13673 to
X3070.375/Y189 on 13679. He enters the continuous Y192 floor at
X3070.4375 on 13680 and runs beneath the final stairs.

The final A starts on 13923 from X3574/Y192 at raw +24. Mario rises to
Y166 and attaches on 13933 with rightward movement stored. The first
forced Right clears collision bit 0 and starts task 2 on 13934. The
clock is 112 and the no-fireworks counter is `$FF`. Camera separation
is 132.5 pixels at the grab. E043's screen-placement donor had 242.5
pixels of separation and depended on a later wrap.

## 8-1 bounces at the base from an underfloor Beetle

Slot 0's final Beetle spawns at X4528/Y184 on 17920. It has fallen to
Y195 for the low stomp on 18269. The first Y192 Mario foot support is
X4755.375 on 18525. The same Beetle slot stays active through the final
stomp. At Y195, `SubtEnemyYPos` adds 62 and wraps to 1, allowing the
actor to bypass terrain checks while it walks beneath later obstacles.

Mario stomps the Beetle at X6005.5/Y195 on 21335. He is at
X6007.25/Y173 and receives vertical speed −4. After a side response on
21336, the next rising update attaches at Y165 on 21337 with leftward
movement stored. `HandleClimbing` clears speed and force. The first
forced Right clears collision bit 1 and moves Mario east to X6010.125.
The second forced Right changes stored movement to right, clears bit 0
and starts task 2 on 21339. The clock is 086 and six fireworks play.
E068's earlier Beetle donor bounced much farther west, touched the flag
while descending at Y158 and spent 62 updates before engine 5.

## Timing and stock transfer

| Segment | Donor playable start → next level | R000 playable start → next level | Donor flag → task 2 | R000 flag → task 2 | Elapsed donor cost |
| --- | --- | --- | ---: | ---: | ---: |
| 4-1 → 4-2 | 7020 → 14810 | 3981 → 6584 | 1 | 126 | +5187 frames |
| 8-1 → 8-2 | 16180 → 21893 | 7933 → 10979 | 2 | 126 | +2667 frames |

The 4-1 route shows what a low bounce at the last gap can enable.
Starting its 253-update underfloor tail at R000's far-side landing on
5209 and granting clock 340 with no fireworks projects task 4 on 5836,
78 updates before the 5914 gate. That projection requires a different
way to reach the lower floor near X3070. The observed carrier takes at
least 5061 walking updates from its first low stomp to the last gap.
For 8-1, even an immediate turn and uninterrupted walking from R000's
Beetle birth on 9669 would reach the observed bounce X on 12624, 2280
frames after R000's flag. A faster stock route needs a local way into
the 4-1 floor or a different way to deliver a late 8-1 bounce. Neither
was demonstrated here.

[Compact evidence](evidence.json) pins both input movies, original-start
traces, the donor collision hooks and the source. Zero new replays ran.

```sh
python3 -B experiments/E274-no-bill-donor-four-one-eight-one/compare.py \
  | diff -u experiments/E274-no-bill-donor-four-one-eight-one/evidence.json -
```
