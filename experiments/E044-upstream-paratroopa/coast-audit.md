# E044: high-pipe negative-coast audit

**Source arithmetic only; no new emulator histories.** This closes the specific
high-pipe jump, negative first walljump step, neutral coast and Right-restart
family described below. It does not bound every controller continuation or
exclude a different collision, enemy interaction or earlier setup.

## Evidence and source

The observed parent is `recovery/candidates/jump-16090-h6.fm2`, SHA256
`0b5ed75e1ef7592c3955883f1b06d2487a736ddc9fe693de20d264da10ffc538`.
Its complete native observations are
`local/experiments/E044/recovery-observed-001/{checkpoints.csv,geometry-ram.csv}`.
The frozen recovery catalog records the original input and observation hashes.

Relevant verified `external/smb1-disassembly/src/prg.asm` locations:

- `SaveJoyp` / grounded Down filter, lines4372–4390; movement-direction update,
  lines4400–4410.
- `PlayerMovementSubs`, line4702; `OnGroundStateSub`, line4735; `JumpSwimSub`,
  line4755. Airborne neutral LR skips friction; a nonzero LR mask calls it.
- `CheckForJumping` / `InitJS`, lines4910–4990: accepted fresh A resets vertical
  fraction/dummy and selects the jump using the old cached speed.
- `X_Physics`, line4991; `GetPlayerAnimSpeed` / `ProcSkid`, lines5055–5088;
  `ImposeFriction`, lines5091–5141. Collision254 removes Right from LR, making
  a fresh LR jump apply Left friction. Subsequent neutral airborne input can
  preserve negative actual speed.
- `MovePlayerHorizontally`, line6487; `MovePlayerVertically`, line6540;
  `ImposeGravity`, line6664.
- Foot checks / `LandPlyr`, lines11180–11234; side checks, lines11235–11305;
  `ImpedePlayerMove` / `NXSpd`, lines11547–11585. A right-side collision skips
  the displacement when raw speed is negative; raw zero is still impeded.
- `ChkInvisibleMTiles`, line11461: the actual X2400/Y144 tile remains `$5f`
  in saved16114/16163 RAM. Descending onto it does not provide support.

The source-derived movement/collision calculation reproduced **400 existing
fields**: 20 fields across16164–16183 of the observed parent, including X,
raw/cache speed, force, facing/moving, running state/timer, Y speed/fraction/dummy,
both gravity forces, jump origin/minimum height, player state, collision mask,
side timer and previous A/B. This validates those observed baseline steps,
not the unexecuted changed histories or a complete emulator model.

## Exact starting states and input scope

At observed16113 the parent is grounded at X2296.0625/Y128, raw/cache40,
force16, facing1/moving1. The hypothetical first leg uses RB or LB on16114,
fresh RBA16115–16146 (32 A frames), then RB through16163. It replaces the old
floor jump and brake. The loaded destination pipe is X2432–2463, topY96 and
bodyY112–128. At16163 the source trajectory reaches Y97, landsY96 through the
foot check, then incurs a right-side displacement. These contact tuples are
**predictions, not measured states**:

| Preparation16114 | Predicted X16163 | Raw / cache | Force | Facing / moving | Collision / timer |
| --- | ---: | --- | ---: | --- | --- |
| RB | 2420.0625 | 0 / 40 | 152 | 1 / 1 | 254 / 16 |
| LB | 2420 | 0 / 40 | 136 | 2 / 1 | 254 / 16 |

LB uses the pre-frame force16, subtracts208 and briefly yields raw39/force64;
the fresh jump restores40. Its total first-leg position cost is1/16 pixel.
The observed parent's ordinary wall contact instead is16163 X2419.1875/Y96,
raw0/cache38/force224/facing2/moving1.

For each predicted contact, the second leg is exactly:

1. Fresh LRBA on16164. With collision254, this applies Left friction. The RB
   preparation gives post-step X2420/raw−1/force180; LB preparation gives
   X2419.875/raw−2/force192. Negative raw speed skips the right-side ejection.
2. No Left/Right until restart `r` in16165–16170; B remains held. Hold A for
   exactly3,5 or6 frames starting16164, then release it.
3. Right+B from `r` through16182, preserving only the stated A hold.
4. Down alone on16183.

Two preparations × three A holds × six restarts = **36 arithmetic cases**.
No force-residue expansion, adaptive search or emulator execution was performed.
The original R000 walljump holds A for two frames; the three-frame option here
is the separately requested higher-arc control.

## Calculated outcomes

Each cell is predicted X after Down16183. Holds3 and5 have landedY64; hold6 is
still atY62, so it cannot enter the pipe from above on16183 regardless of X.

| R restart | RB / A3 | RB / A5 | RB / A6 | LB / A3 | LB / A5 | LB / A6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 16165 | 2424.8125 | 2424.6875 | 2424.75 | 2431.25 | 2431.5 | 2431.5625 |
| 16166 | 2424 | 2423.8125 | 2423.875 | 2429.5 | 2429.8125 | 2429.9375 |
| 16167 | 2424.9375 | 2424.75 | 2424.8125 | 2427.875 | 2428.25 | 2428.3125 |
| 16168 | 2424.0625 | 2423.375 | 2424 | 2428.75 | 2429.125 | 2429.1875 |
| 16169 | 2425.875 | 2425.8125 | 2425.8125 | 2427.375 | 2427.625 | 2427.75 |
| 16170 | 2425 | 2425 | 2425.0625 | 2425.875 | 2426.1875 | 2426.3125 |

The best valid-height result, X2431.5, is4.5 pixels short of the X2436 minimum.
Longer A does not clear the critical side tile earlier: holds3/5/6 all haveY72
on16168, while the side sample must be atY71 or above to miss row96. Hold3
reaches its top landing band on16178; hold5 on16182; hold6 on16184.

A deliberately generous acceleration bound also closes these exact prefixes.
After16169, let X and signed raw speed be the calculated pair. Grant two raw
speed units on every remaining update, ignore caps and Down slowdown, and grant
no further losses. Each raw unit contributes1/16 pixel. Across all36 pairs:

`max[X16169 + (14 × speed16169 + 2 × (1+...+14))/16] = 2433.875`.

The maximizing pair is X2419/raw2 from the LB preparation/restart16165 cases.
Even this allowance is **2.125 pixels short** on16183. The bound assumes the
defined forward recovery through the observed pipe geometry, with no additional
rightward collision displacement or other X writer after16169. It is not a
claim about a different mechanic that adds such displacement.

## Conclusion

The objection to the original extra-ejection claim was correct: negative coast
can avoid it. The saved pixel does not compensate for the lost acceleration in
this finite family. No new input family was defined or run from these
calculations, no faster room or finish was claimed, and no record was changed.
