# E163 · Prepare both-direction facing at the second 4-2 brick strip

R000 finishes at 17,868 displayed frames. E122 reaches the
correct 4-2 source pipe on 7161 and the World 8 pipe on
7711. Test whether a new camera hold can carry enough
position for an actual 47/0 source latch by 7160. A World 8
pipe latch by 7710 could advance playable 8-1 from 7933
to 7912 under the measured loading phase. Score actual
arrival and the calibrated full finish for a qualifying route.

## Hypothesis

E151 reaches X876.6875 at camera 745 on the last held
update with the western low contact. E130's earlier variant
reaches X876.75 at that camera. Both need X877 for 132
integer pixels of separation. A prior local arithmetic
comparison of the earlier western contact found X877.4375
when it granted both-direction facing at the same stop.
That opening state was hypothetical. The rightward restart
after the last inward correction can gain more acceleration
when facing remains different from the moving direction.

`OnGroundStateSub` can set facing to 3 with Left+Right.
`X_Physics` selects the walking cap on that preparation,
and `CheckForJumping` gives the lower jump class at a cache
of 24. The airborne `JumpSwimSub` preserves facing.
Move the launch and hold to account for that different arc
instead of assuming the running-class A11 contact transfers.
Use actual controller inputs on the pinned, unmodified game.

## Bounded scout and recovery

Replay the exact E130 `fast-descent.fm2` through 6921, at
X810.5625/Y176, grounded at raw speed 40. Set Left+Right+B
once on 6922–6933. Take a fresh Right+B+A one to three
updates later, using B alone on any intervening updates.
Hold A for 10–29 updates and use Right+B otherwise. Preserve
the original commands and controller 2. The 720 changed
histories and restored comparison end at 6964, with at
most 37,967 native frame advances. Record actual facing,
first brick stop, upper floor and the closest visible
approach. An eligible stop has facing 3, retained 47/0,
speed zero and side timer 16 at X851–865/Y112–136.

Rank distinct post-contact states on useful camera offset,
X and early contact. Retain up to six distinct stop states,
one per contact frame, camera and Y group. For each, press
Left+B once on the first, second or third update after the
stop. Compare B alone and one Right+B pulse on update 3, 5
or 7 before running again on updates 6–11. Use B alone on
the other setup updates and inherit the original movie
through the selected stop. After the restart use Right+B.
Score the last held-camera sample and live X at 6982 in
bounded batches of at most 72 variants per selected stop.
If a usable state remains within reach of separation 132,
compare the exact E147 ground movement from its measured
lower-floor landing before trying the gap and source brake.
The optimistic ordinary position cutoff on 6982 is X911.625.

```sh
python3 experiments/E163-four-two-second-strip-facing/scout.py --check
python3 experiments/E163-four-two-second-strip-facing/scout.py
python3 experiments/E163-four-two-second-strip-facing/scout.py --recover
```

Keep bulk observations in ignored `local/experiments/E163/`.
Verify representative new movement histories from power-on
with pinned FCEUX before drawing timing conclusions.

## Additional inward-foot positions

The routine scout finds 277 facing-3 stops. The six
offset-first recoveries start west of integer X852, so
the right foot at X+12 misses the X864 brick. Their
best held camera is 739 at X861.125. The scout also
produces deeper stops that already overlap the brick
with the right-foot probe. The farthest is X855.75/Y117
with camera 744 on 6950. These stops can test the inward
foot response directly even though the starting offset
is one pixel smaller than the western group's.

Select two distinct earliest and two distinct deepest
face-3 stops at X852 or farther right, Y117–127 and
nonnegative vertical speed. Rank by frame then X, or X
then frame, respectively. Deduplicate repeated states
and run the same fixed recovery for each selected stop.
Score the last held update and the live 6982 position.

```sh
python3 experiments/E163-four-two-second-strip-facing/scout.py --recover-deep
```

## Verified result

All 720 scouts and 600 recoveries completed with one
restoration check per batch. Two recoveries reached 132
integer pixels of separation. In the [stronger held-camera
movie](candidates/both-facing-hold.fm2), Left+B on 6951
starts nine consecutive eastward corrections through 6959,
with camera 744 throughout. Mario reaches X876.375 at
raw 22 on 6974 while the hold still has one update left.
He retains separation 132 at X889.4375 on 6982.

The [earlier restart](candidates/earlier-restart.fm2)
begins from the 6949 stop and reaches the strongest X on
6982, X894.5625 at raw 34 with separation 130. Even a
generous acceleration allowance from all 600 measured
lower-floor states reaches at most X899.0625 at 6982,
12.5625 pixels short of the ordinary X911.625 continuation
cutoff. The late short-cache arc can build the required
offset. Its measured restart timing leaves too little
forward position for the earlier source-pipe route.

Pinned FCEUX 2.8.0 confirms both movies from power-on
through 6982 with 67 matching full game RAM snapshots.
No candidate qualified for the gap and source-pipe
continuation. No earlier playable 8-1 or displayed finish
was measured. An earlier deep stop could test the same
offset with time to carry it forward. [Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E163-four-two-second-strip-facing/candidates/both-facing-hold.fm2 \
  --out local/experiments/E163/fceux-hold-001 --start 6950 --end 6982
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E163-four-two-second-strip-facing/candidates/earlier-restart.fm2 \
  --out local/experiments/E163/fceux-restart-001 --start 6949 --end 6982
python3 experiments/E163-four-two-second-strip-facing/catalog.py
```
