# E462 · Test the 6969 jump’s ceiling and lift thresholds

R000 is the full-run reference. E452’s 6969 backward-facing
jump gains 5/16 pixel over E441 on 6982. With A held for four
updates, the run clears the ceiling but enters the lift’s west
band on 6986 with a measured 11-pixel top overlap and a side stop.
Stock top support requires at most five pixels of downward overlap.
The longer hold hits the X896/Y144 coin brick on 6976 at
X903.0625. The head uses X+8, so clearing that column requires
X904 before the probe. Test whether real acceleration preparation
can move either contact across its threshold while keeping the
bridge pace. E457 covered the A holds with one fixed preparation
and trimmed the later 6969 A7 and A9 roots. E453 varied earlier
ground motion with the 6970 jump date fixed.

## Starting state and bounds

Start from the original-start E130 thin-strip movie after 6963
at X876.75/Y176, raw24, force140, camera X745 and timer1. Use the
verified ordinary horizontal recurrence and the settled floor.
`PlayerCtrlRoutine` filters grounded directions before
`CheckForJumping` and `X_Physics`. The fresh jump preserves the
pre-jump facing and picks a vertical class from cached speed.
`BlockBufferColli_Head` and `PlayerHeadCollision` can shorten the
rise under the coin brick. E420’s normal phase, verified from the
lift box, descends about one pixel per update. The A4 motion data
and FCEUX lift boxes establish the actual side and top margins.

1. Before the 6969 A edge, allow all 32 combinations of NES
   direction bits and B on each of 6964–6968. For the 6969 running
   jump and its airborne approach to 6986, allow every horizontal
   mask, including Left+Right, with or without B. Consider
   nonnegative ordinary eastward motion with no side ejection.
   Take all cached-speed-25-or-higher roots for the running jump
   profile. The calculation grants unobstructed X motion. Merge
   equal horizontal movement states by farthest world X and keep
   one controller path per state. Bound the widths to 35,000
   states and the comparison to 2 million movement checks. Record
   the greatest X before the 6976 head probe, before the 6985
   earliest horizontal lift band, and on the bridge. Score
   directly against the X904 and X927 thresholds in sixteenths.
2. Use only pinned local FCEUX from power-on for the controlled
   gameplay checks. Replay the E452 A4 controller control and
   at most two selected changed histories through 7056. Give the
   strongest measured 6976 X path an A5 release. Consider a
   different phase or ground input history at similar X with A4.
   Allow up to two capped Right omissions if all strongest X
   trajectories share the same initial controller sequence. Keep
   A, B, controller 2, and FM2 commands outside the planned edits.
   At most 22,000 successful emulated updates from power-on are
   in scope. Compare to the matched original checkpoint and the
   E452 A4 archived rows, then score live shore X and the camera
   gap. Retain a useful gain FM2 only when it survives to shore.
3. A live earlier-source pace at gap132 earns a separate source
   continuation. A correct intended latch must survive descent
   and reach earlier World 8 and playable 8-1 before any full-run
   timing claim. Keep all bulk or failed output in
   `local/experiments/E462/`.

## Results

The ordinary movement comparison finishes all layers in **393,684**
checks, peaking at **4,211** retained motion states. The strongest
paths at all three checkpoints use the existing running preparation
and Left+B on 6968. None of the extra controller masks extends
X in this bounded running-jump family.

| Frame and check | Farthest granted X | Threshold margin |
| --- | --- | --- |
| 6976, avoid the X896 coin-brick probe | 903.0625 | 15/16 pixel short of X904 |
| 6982, retain the bridge lead | 918.0625 | Ties the existing 5/16-pixel lead over E441 |
| 6985, reach the west lift band a frame earlier | 925.5625 | 23/16 pixel short of X927 |
| 6986, before lift correction | 928.0625 | Within the west side band |

All three power-on FCEUX replays complete through 7056. The A4
control matches all **94** E452 archived RAM samples, and all
three histories match the model for all **22** dry horizontal
updates through 6985. The A5 tape still bumps the coin brick on
6976 at X903.0625/Y141. The tile changes from `$c0` to `$23` and
vertical speed becomes zero. It arrives underneath the lift on
6986 with a 34-pixel top-depth difference. Both A4 histories keep
the same X through the 6982 bridge but have 11 pixels of depth
when they reach the lift on 6986. The west correction leaves
X927.0625 and raw zero. The following update produces a second
west correction, leaving X926.0625 at the same camera X797.

Omitting Right on **6976 and 6977** preserves A4’s X and both
contact dates. The two coasts change the force at the stop from
64 to 176. After the correction, they gain **1/16 pixel** on 6989
and **5/16 pixels** on 7000 at the same camera, reaching
**X934.125/Y202**. This briefly gives integer gap 137 compared
with 136 in the A4 control. Mario is falling into the pit in both
movies. Even granting +2 raw per update after just the first
stop and full running cap afterward, with no further collisions,
the original contact projects to X1318.3125 on 7152. That is
18.3125 pixels short of the ordinary source pace, before accounting
for the real second stop and missed support. No changed movie
qualifies as a shore carry or for a source timing trial.

```sh
set -o pipefail
experiment=experiments/E462-four-two-6969-lift-balance
python3 -B "$experiment/balance.py" | diff -u "$experiment/evidence.json" -
```

[Evidence](evidence.json) · [Result rows](results.csv)
