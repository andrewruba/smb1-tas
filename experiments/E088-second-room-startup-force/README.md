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

## Startup results and second transfer

All 307 changed fixed histories completed. A 1/8-pixel lead on 15942 and
15943 fades before the lower floor, and no changed trial enters the
raised pipe. The independent beam completes 468,000 branches and likewise
finds no lead surviving the lower-floor landing. It produces a different
full-speed [next-pipe launch](candidates/early-next-pipe-takeoff.fm2),
with a fresh A on 15972, six frames before R000's actual 15978 takeoff.
At 15976 the new route is X1953.5625/Y107 with raw40, and R000 has the
same X and speed at Y128.

The single early hop may land on the following floor soon enough to
alter the setup at the Piranha Plant on the lower X2112 pipe. Use the
beam movie through 15971 and retime that hop across 15972–15978, holding
A for one to eight updates. Use Right+B on the remaining updates through
16035. Compare the actual next floor contact, racing line and position
when the plant first becomes dangerous. The 56 histories use at most
19,683 native updates including controls.

Independently test using **one** jump to cross the Piranha, before the
existing brief landing that triggers the usual second hop. E046's two
short clearing jumps take off from the same active pipe on 16036 and
16037, then reach ground on 16064 and 16065. The ensuing ascending stomp
on 16069 preserves gravity 40 but reaches the following pipe on 16099
at Y138 or Y135, too low for clean support. An earlier floor landing
could permit an earlier rising intercept. A longer original floor jump
could instead clear the plant and intercept the Paratroopa directly.
In verified `prg.asm`, `JumpSwimSub` changes gravity based on A/vertical
phase, `ChkForPlayerInjury` allows a rising stomp against ID14, and
`SBnce` sets vertical speed without resetting the existing gravity.
The next pipe's side probe starts at Y136 and its foot landing accepts
Y128–132. Measure both actual collisions.

Use the exact near-miss parent through its floor landing on 16025.
Hold Right+B and jump on 16026, 16027 or 16028, holding A for one to
sixteen updates. Try each trajectory without a second jump and with
a fresh, 32-update A hold starting on each 16060–16070 update. Observe
full-speed support on either pipe, first following floor contact,
Paratroopa demotion, and the next gap's floor landing through 16134.
The 576 histories use at most 79,027 native updates. Compare the early
floor with E046 at 16064 and the far-gap floor with E044 at 16131.
Only an improved approach position, stronger stomp or an earlier viable
support earns another return through the raised pipe.

```sh
python3 experiments/E088-second-room-startup-force/transfer.py --early
python3 experiments/E088-second-room-startup-force/transfer.py --plant
```

### Start before R000's first floor landing

In the 56 early-launch transfers, 15 are already on the next floor at
the first measured page-8 position on 16014. The [selected route](candidates/early-full-speed-floor.fm2)
jumps on 15972 with A held six frames and reaches X2048.5625/Y176 at
raw speed 40 and force 20. R000 first grounds on this floor on 16025.
This gives an earlier place to launch a single jump over the lower pipe
and its plant. The independent 576-history plant batch from R000's 16025
state clears the plant directly and grounds as early as 16059, five
frames before E046. In that batch, the first full-speed next-pipe support
is 16104, the far-gap floor ties E044 at 16131, and all ascending stomps
land on 16069. The earlier floor by itself does not advance those gates.

Test the plant approach again from the measured 16014 floor state. Jump
on any of 16015–16025, holding A for 1, 2, 3, 4, 5, 6, 8, 10, 12 or 16
updates. Include the single-jump route and a second fresh jump on
16058/60/62/64/66/68 held 32 updates. The remaining inputs are Right+B.
Use the same plant, stomp, next-pipe and far-floor checks through 16134.
Maximum 108,654 native updates for 770 changed histories and the controls.
An earlier full-speed far-floor contact or a different supported approach
can be tested through the actual raised pipe and fish-room transition.

```sh
python3 experiments/E088-second-room-startup-force/transfer.py --early-plant
```

### Use the resulting earlier far-gap floor

The earlier floor supplies a [one-hop clearing route](candidates/one-hop-past-plant.fm2)
that clears the plant, reaches X2161.0625/Y176 at 16059, jumps again,
and obtains X2273.5625/Y128 at 16104. Its next floor landing on 16131
matches E044's time and remains two frames ahead of R000's 16133 ground
contact. At this new landing Mario is X2341.0625/Y176, raw speed 40 and
force 72. The stock-clock direct transfer supplies the same pose with
force 80. The ordinary later approach waits until 16135 to jump, so test
16132–16134 from true ground as well. E081 instead takes off from the
earlier decorative pipe at Y128.

Use the 16131 checkpoints from the new clearing route and the E044
original-start `jump-16090-h6.fm2` control. Try approach jumps on
16132–16135 with A held 21, 23, 25, 27, 29 or 31 updates. For launches
after 16132, include a single grounded Left on the preceding update or
leave Right+B. Use rightward steering for the first eleven jump updates
and coast afterward. Include a single Left brake on 16155–16158, or
no brake. At 16164–16182 restore the E017 near-miss sequence, with three
additional variants that extend the walljump A hold to five updates,
coast one extra update before resuming Right, or press Left with the
first A. Test Down alone on 16183–16185. Each seed supplies 840 histories
and a ceiling of 259,469 native updates including the controls. Score
actual entry and correct fish-room control through 16420.

```sh
python3 experiments/E088-second-room-startup-force/wall.py --seed early
python3 experiments/E088-second-room-startup-force/wall.py --seed e044
```

## Verified outcomes

Pinned FCEUX places the [early-floor route](candidates/early-full-speed-floor.fm2)
on Y176 at X2043.5625 at frame **16012**, two updates before the native
milestone begins accepting the next page. This is 13 frames ahead of
R000's 16025 floor landing at the same raw speed. Both later plant families
reach the far floor on 16131, two frames early, and the strongest early
plant branch preserves that contact in FCEUX. Its second jump bypasses
the first Paratroopa and lands on the decorative pipe at full speed.

The 1,680 wall entries include 80 duplicates. Across both batches,
20 changed histories enter the raised pipe on 16184 and reach playable
fish control on 16354. Another 58 enter on 16185 and reach the fish room
on 16355. No changed entry is earlier than 16184. The best observed
grounded Down contact on 16183 repeats the 1/16-pixel miss at X2435.9375
with force 220. A different earlier exit run-off or contact would still
need to advance the actual entry.

Three pinned FCEUX replays supply exact grounded tails at 16178.
`ground.py` checks the E017 source model against all five updates in
each replay, then checks all 3,888 sequences of its original six masks
before the final Down. The maximum remains X2435.9375. These cases
cover only the three observed starts and their grounded movement model.

The [retained continuation](candidates/early-floor-room-tie.fm2) replays
from power-on in pinned FCEUX 2.8.0. It reaches the fish room on 16354,
water on 16719, and the internal axe on 17867. Review of the capture
sequence confirms the displayed axe frame on 17868 and the ending
event on 18757. R000 remains the project best.

E088 completed 3,389 changed fixed trial entries and 468,000 adaptive
controller branches. [Compact evidence](evidence.json) contains the
counts, replay comparisons and hashes. With the local output in place,
run `python3 experiments/E088-second-room-startup-force/catalog.py` to
rebuild it.
