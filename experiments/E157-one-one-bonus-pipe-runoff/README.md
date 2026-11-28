# E157 · Carry more speed away from the 1-1 bonus pipe

R000 starts playable 1-2 on 2486 and finishes in 17,868
displayed frames. The known ending needs the six-interval
timer by 1816 for the earlier 2465 split. The full timing
score is the displayed axe verified from power-on in pinned
FCEUX 2.8.0, with the ending checked separately.

The E116 faster surface route carries a 5/8-pixel lead to
the first flag-base contact on 1281. It stops at a deeper
height but does not retain the right-foot overlap on the
next update. The stock foot probe adds 12 pixels. An
ordinary first rightward collision pushes Mario one pixel
west. Pre-contact X3157 would retain X3156 and keep the
right foot over the base. On the stock capped line 1281 is
X3155.9375. A gain of 1.0625 pixels permits the retained
foothold if the earlier-drop height also survives. Neither
retained overlap nor an earlier end is assumed from X alone.

Test a different hop or grounded run from the bonus pipe
exit. R000 is X2616/Y144, raw zero on 1048. It hops from
the pipe on 1050, lands on the same top on 1070, and
uses Left on 1072 to carry an opposite facing into the
airborne acceleration off the east lip. Earlier ground or
a different facing transition could advance the crown of
the running profile. In the verified source, `CheckForJumping`
selects jump height from the cached speed, `GetXPhy2` can
double friction, and `LandPlyr` sets the grounded state.

## Fixed first batch

Use the exact R000 prefix through 1048. Try a jump on
1049–1055 and hold A one, two or three updates, or omit
A. If the planned launch is after 1049, use one of neutral,
Right+B, Left, Left+B, Left+Right or Left+Right+B on the
preceding frame. Use Right+B before that preparation.
Use Right from launch onward, except for Left on one of
1070–1074 and Right+B the update before it, and use
Right+B again from 1086. Preserve controller 2 and every
original movie command. Add one comparison with only the
measured E090 surface edits through 1083.

Deduplicate the at most 840 configured inputs and run
through 1088 with an automatic replay comparison. Observe
actual pipe-lip support, first running cap and final floor.
The stock full-speed pose on 1086 is X2668.5/Y176. A
full-speed floor at X2669.5625 or a new useful position
or motion phase earns a separate measured flag approach.
The earlier timing gate needs a real 1-2 split. Keep all
exhaustive results under ignored `local/experiments/E157/`.

```sh
python3 experiments/E157-one-one-bonus-pipe-runoff/runoff.py
```

## Grounded departure

The first batch completes 741 distinct changed movies and
the restoration comparison. The best new [hop](candidates/short-hop.fm2) reaches
X2668.5625 on 1086, 1/16 pixel ahead of R000. The E090
comparison reaches X2669.0625 on the same frame. Its 9/16
pixel surface lead precedes the later stair preparation.

The initial no-hop policies use Right without B from their
nominal launch. A fast grounded run can instead keep B and
insert short Left+Right pulses once Mario approaches raw
speed 11. At that threshold the speed reset on mismatched
directions stops applying. The next Right+B input can use
doubled running friction before changing facing back.

Use Right+B, Left+Right, or Left+Right+B on 1049 and keep
Right+B through 1088. Include no pulse or one to four
Left+Right pulses starting on 1058–1064, with one Right+B
update between pulses. Independently include no turn or
one Left on 1070–1077. Apply the turn where it overlaps a
pulse. Use no A during the departure. Deduplicate the 783
configured histories and compare the regular-speed floor
with the first batch before transferring a new approach.

```sh
python3 experiments/E157-one-one-bonus-pipe-runoff/runoff.py --ground
```

The grounded batch completes 780 distinct changed histories.
Its [fastest route](candidates/grounded-runoff.fm2) reaches X2664.3125/Y154 on 1086 with raw
40. It is 4.1875 pixels behind R000 and remains airborne.
It supplies a different drop but can no longer gain position
through ordinary capped motion from that point.

## Exact last-contact screen

Start from the E090 comparison's 1069 X2632.5/Y141, with
raw 24, force 240 and facing 3. Reuse the E127 movement
and small-player terrain checks with the observed E025
surface tiles. Compare the full modeled motion tuple with
the native baseline, E090 comparison, fastest new hop,
and the fastest new hop's pinned FCEUX observations.

Enumerate every distinct direction, B and A input class
through 1086, with the grounded Down filter. Keep paths
that could reach the E090 position X2669.0625 under the
optimistic motion limit. Measure the best full-speed floor
position. Stop with incomplete evidence above 250,000
retained states or two million transitions. A better pose
would earn a native replay before the flag experiment.

```sh
python3 experiments/E157-one-one-bonus-pipe-runoff/lip.py
```

The model matches 68 saved updates and completes 2,024
transitions. The best full-speed floor pose ties E090's
X2669.0625. Its lead supplies only 9/16 pixel at frame
1086, compared with the projected 17/16-pixel requirement.
The first-hop comparison therefore earns no new flag-base
continuation. The model starts on 1069 and does not bound
other first jumps before that frame.

Pinned FCEUX 2.8.0 confirms both selected movies from
power-on, with all 41 overlapping full game RAM samples
matching in each. No earlier flag or 1-2 transition was
measured. [Evidence](evidence.json) · [Results](results.csv)

```sh
cp experiments/E157-one-one-bonus-pipe-runoff/candidates/short-hop.fm2 local/experiments/E157/hop.fm2
cp experiments/E157-one-one-bonus-pipe-runoff/candidates/grounded-runoff.fm2 local/experiments/E157/ground.fm2
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E157/hop.fm2 --out local/experiments/E157/verify-hop-repeat \
  --start 1048 --end 1088
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E157/ground.fm2 --out local/experiments/E157/verify-ground-repeat \
  --start 1048 --end 1100
```
