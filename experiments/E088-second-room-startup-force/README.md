# E088 — Carry a second-room startup lead into the raised pipe

R000 starts playable 8-4 room two on 15917 and enters the raised pipe on
16184, reaching playable fish-room control on 16354. The E017 near-miss
movie finishes its Down update on 16183 at X2435.9375. The entrance needs
at least X2436 with a valid foot collision. E038 tested a combined approach
from 16070, after the existing startup and three intervening landings.
E070 tested omitting the initial short hop to jump directly from the
arrival pipe. Its best direct landing was still 3.5625 pixels behind R000
at 15976. This experiment searches the earlier short-hop recovery and
tests carrying any lead into the exact near-miss continuation.

The two parents share their entire input sequence up to 16070. At 15917
Mario is X1848/Y144, raw speed and horizontal force zero, on the arrival
pipe. R000's one-frame 15919 hop lands on that pipe on 15939 at X1866/Y144,
speed 24 and horizontal force 240. A Right+B update reaches raw speed 26.
The Left input on 15941 prepares doubled airborne friction for the run-off.
R000 reaches raw speed 40 on 15949, the lower floor on 15954, and the
second pipe on 15971 at X1941.0625/Y128.

`X_Physics` and `ImposeFriction` in the verified `prg.asm` choose speed
cap and adder using the saved facing, cached speed and running state, and
write the new force even when the integer speed is capped. The last
airborne inputs and the first grounded LR, Left, or Right update can
therefore change the next accelerating update. The original branch on
the arrival pipe gives an opportunity to move that landing or preserve
a different remainder before the running transition. A transient X lead
while still airborne does not establish a route improvement.

Run two independent screens from [E017's near-miss movie](../E017-acceleration-physics/wall/candidates/pipe-one-sixteenth-short.fm2).
The fixed screen reuses the ordinary V2 harness. An adaptive screen uses
the unchanged E037 native startup beam because the bounded harness does
not choose new branches from intermediate observations. Both replay the
original start and assign only controller inputs. Commands and controller
2 stay inherited, including simultaneous directions.

## Fixed force and run-off screen

Branch after 15932, retaining the original jump. Independently leave the
airborne schedule alone or replace one input on 15935–15939 with neutral,
Right or Left. On 15940 use Right+B, Right, Right+A or LR. From 15941
through 15949 hold Right, with an optional single Left or LR on 15941,
15942 or 15943 to prepare facing. Restore the exact near-miss suffix on
15950. Deduplicate identical complete pad histories, including the
automatic control. The deduplicated batch has 307 changed histories, a restored
parent control, and a ceiling of 166,724 total native updates. Measure actual raised
pipe entry and expected fish-room control through 16420. Also keep the
first next-pipe support and both the 16070 and 16183 positions and forces.

## Adaptive arrival screen

Branch after 15917. Expand every one of 32 possible masks over Left,
Right, Down, B and A per retained state through 15976. Use the exact
E037 physics buckets, protected near-miss parent and ranking `X + 3 *
signed_speed / 16`. Width is 256 and the ceiling is 483,328 updates in
the beam. The worker uses complete in-memory savestates, checks restoration
and repeats the original branch. Per-layer RAM merging and bucket pruning
are heuristics. Keep up to 32 final exports, the X and acceleration
leaders per frame and the useful native archive. Use the actual positions
at 15954 and 15971 to distinguish early floor and pipe landings from a
lead outside the intended route. Only a retained lead, different useful
contact or exact useful force state qualifies for a further continuation.

Any correct engine-3 raised entry on 16183 or earlier must survive to the
complete playable fish-room state (castle 101/12, page 12) earlier than
16354. Continue that movie through the fish turnaround, water, final room
and ending. A record requires the calibrated displayed axe before 17868
in pinned FCEUX 2.8.0 from the original start.

```sh
python3 experiments/E088-second-room-startup-force/search.py --check
python3 experiments/E088-second-room-startup-force/search.py --fixed
python3 experiments/E088-second-room-startup-force/search.py --beam
```

Keep full native traces and unselected exports under ignored
`local/experiments/E088/`.
