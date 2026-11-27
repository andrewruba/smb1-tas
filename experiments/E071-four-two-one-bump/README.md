# E071 — Carry the first 4-2 offset under the second coin block

## Hypothesis and objective

R000 starts playable 4-2 at 6584 and playable 8-1 at 7933. The original-start
E017 route enters the correct underground source pipe at 7163, starts the
warp area at 7238 and enters its left pipe at 7714. The earlier same-path
8-1 loading gate conditionally needs the last pipe by 7710 or the source
pipe by 7159 with the retained warp-area traversal. A correct earlier
8-1 still needs a full-run replay at the calibrated displayed axe endpoint.

[Miniland's Lightning 4-2 guide](https://www.speedrun.com/smb1/guides/elaz6)
documents retaining the first bump's extra distance from the camera and
combining a later bump with a walljump on the source pipe. The archived
Maru no-L+R controller movie supplies a measured first-bump state and a
slower second bump. In E063's original-start FCEUX trace it has
X818.4375 near frame 6939 and roughly 123px of separation. After its
second bump it reaches X866.4375 on 6970 with speed 26 and separation
132.4375, then enters the correct source pipe at 7169. The guide and
this movie are distinct sources. The movie is a documented starting
point for the first bump.

Is there enough time to move the second offset gain down to the source
pipe? Keep the first bump from the donor and stay on the floor below the
second coin blocks at X864–911, Y144. Running below can preserve speed
instead of slowing for the second bump. A fresh jump from the lip then
crosses the gap starting at X912. The next continuous floor starts at
X1008, so the right foot can first sample it with integer Mario X996.
Relevant source includes `L_UndergroundArea2`, `CheckForJumping`,
`PlayerBGCollision`, `LandPlyr`, `ImpedePlayerMove`, `ScrollHandler`
and `ParseRow0e`. The restored state's actual speed and camera offset
matter, since a straightforward full-speed source-pipe approach can
overwrite the needed destination before pipe entry.

## Fixed initial bounds

The parent is R000, with its full movie prefix through 6584. Transfer
only controller 1 from the already recorded E063 neutral-port version
of Maru's donor on frames 6585–6938. This gives every changed route the
same initial bump attempt. The first control copies the entire donor P1
suffix through 7045 to check whether the donor movements transfer.
The second control does no later jump. For the 96 direct histories use
Right+B from 6939 through 7045, with a fresh A on each frame 6968–6979
and a hold of 10, 13, 16, 19, 22, 25, 28 or 32 updates. Every protocol
leaves R000's header, command bytes, controller 2 and other P1 rows
unchanged. The timing state derives from the original start.

This is 98 changed histories and an automatic R000 baseline, with one
restoration control, 52,684 total native advances and up to 2,475 context
snapshots. The initial phase ends on 7045. Observe restored first-bump
position, cap at the lower block, accepted lip jump, live far floor,
forward speed and separation. A different competitive far-side route
would justify a separately defined and frozen later continuation. No
pipe or record outcome is assigned to the pilot.

```sh
python3 experiments/E071-four-two-one-bump/pilot.py
python3 experiments/E071-four-two-one-bump/pilot.py --check
python3 scripts/try_inputs_v3.py --config local/experiments/E071/generated/under-block.json --check
python3 scripts/try_inputs_v3.py --config local/experiments/E071/generated/under-block.json \
  --out local/experiments/E071/under-block-001
```

Source and starting comparison pins are in `definition.json`.
Keep large gameplay outputs under ignored `local/experiments/E071/`.

## Lower passage result and upper continuation

The 99 native episodes and restoration check completed. The imported control
reproduces the first bump at the same positions as the verified donor.
The selected under-block route reaches X878.4375/Y176 at speed 40 on 6963,
with 122.4375px of camera separation. It clears the gap at floor level in
this family, but reaches X1023.6875/Y176 on 7045, trailing the transferred
two-bump control by 25.875px. The lower passage leaves only 126.6875px
separation on that final frame. A direct running lead did not survive.

The upper contact is distinct. The transferred control is already on the
floor after 6936 at X810.9375/Y176. Its later launch at 6940 reaches
X850.9375/Y123 on 6952, then hits the X864 block on the next update. Pressing
A up to three updates earlier may clear that side probe at Y119 or higher on
screen. The blocks at X864–911 have their tops on Y144 and can support a
grounded Y112 takeoff. A new jump from the top would cross the gap without
dropping into the lower lift. The first update must start grounded, and the
second A must be fresh after landing.

Use the exact selected native transfer movie, branch after 6936 and end 7045.
Hold Right+B throughout each changed history. Try the 32 combinations of
takeoff 6937–6940 and first A duration 10, 12, 14, 16, 18, 20, 23 or 28.
Each tests the unassisted continuation. Also try a second fresh-A takeoff on
6964–6976 inclusive in steps of two, with holds of 9, 18 or 28, wherever one
A-free frame separates the first hold from the second press. This makes
680 changed histories and one automatic imported control, plus one
restoration check. The native budget is 81,274 frame advances and 17,025
event-context snapshots. Select an actual upper landing, a new launch and
a competitive far-side state through 7045 before expanding either later
pipe contact.

```sh
python3 experiments/E071-four-two-one-bump/upper.py
python3 scripts/try_inputs_v3.py --config local/experiments/E071/generated/over-block.json \
  --movie experiments/E071-four-two-one-bump/candidates/transferred-control.fm2 --check
python3 scripts/try_inputs_v3.py --config local/experiments/E071/generated/over-block.json \
  --movie experiments/E071-four-two-one-bump/candidates/transferred-control.fm2 \
  --out local/experiments/E071/over-block-001
```

The 681 upper episodes completed with a passing restoration check. There
were 447 full-speed clearances of the west edge, 431 full-speed landings on
top, 312 observed fresh jumps from the blocks and 312 far-floor arrivals.
The selected movie first clears the west side at X853.4375/Y117 on 6953,
lands at X885.9375/Y112 on 6966, jumps again on 6970 and is grounded across
the gap at X1025.9375/Y176 on 7022. It reaches 7045 grounded at X1083.4375
with raw speed 40, camera 961 and destination 47/0. This is 33.875px ahead
of the imported two-bump control and 44px ahead of R000 on the same frame.

## First-pipe transfer and original-start replay

The next pipe begins at X1152/Y160, with a Piranha at X1160. The verified
[E042 measured-contact geometry](../E042-top-clip-force-phase/direct-pipe/README.md)
identifies Y135 as the last height that clears the near side, and its
ordinary jump held A for 26 frames starting at X1106.8125. That passage
landed on raised blocks at X1204.3125/Y112 at full speed. The earlier route's
phase and fractional X differ. At the current X1083.4375 state test fresh
A on 7054–7065 inclusive with 20, 22, 24, 26 or 28 held updates. Hold
Right+B continuously from completed 7045 through 7099. There are 60 changed
histories and two controls, a 10,393-update budget and at most 610 context
snapshots. The milestone is grounded cap speed on the raised blocks,
with the source pipe target still 47/0. These ordinary transfers test
whether the new block route retains its time advantage into the next
piece of distinct terrain.

Replay the selected upper movie from power-on in pinned FCEUX to 7045.
Compare common player, input and timing bytes across the recorded native
trace windows. Original-start replay stops before any later inherited
controller inputs become relevant. The caps and file pins are in
[the continuation definition](definition-first-pipe.json).

\`\`\`sh
python3 experiments/E071-four-two-one-bump/pipes.py
python3 scripts/try_inputs_v3.py --config local/experiments/E071/generated/first-pipe.json \
  --movie experiments/E071-four-two-one-bump/candidates/over-block.fm2 \
  --out local/experiments/E071/first-pipe-001
python3 scripts/measure_timing.py --limit 7045 \
  --movie experiments/E071-four-two-one-bump/candidates/over-block.fm2 \
  --out local/experiments/E071/over-block-fceux-001
\`\`\`

The first-pipe pilot completed 61 episodes with a passing restoration
check. Thirty cleared the first pipe and five landed on the elevated
bricks at full speed. The selected jump uses A7058–7083, with Right+B
throughout. It lands at X1205.9375/Y112, raw 40, camera 1083 on 7094,
and reaches X1218.4375/Y112 with the same speed and target on 7099.

## Tall-pipe transfer

The E042 ordinary route used one ground Left+B update to face away from
the next pipe, then a 14-update running jump over the X1248/Y96 pipe and
its plant. Its full-speed top landing was X1276.75/Y64. The E071 branch
moves on a different plant phase. From the selected first-pipe movie
after 7093, test fresh A on 7095–7102 inclusive, hold it for 8, 10, 12,
14, 16, 18, 21 or 24 updates, and independently include or omit one
Left+B update immediately before A. Use Right+B otherwise through 7152.
This covers 128 changed histories, one automatic control and one
restoration replay, for at most 14,763 native updates and 2,580 context
snapshots. Observe full-speed landings, plant clearance, position and
Y on the approach to the X1344 source pipe, and the wrong-warp pointer.
The pass over the tall pipe must be competitive on position and Y before
using it to test a last offset gain or earlier pipe entry.

\`\`\`sh
python3 experiments/E071-four-two-one-bump/tall.py
python3 scripts/try_inputs_v3.py --config local/experiments/E071/generated/tall-pipe.json \
  --movie experiments/E071-four-two-one-bump/candidates/first-pipe.fm2 \
  --out local/experiments/E071/tall-pipe-001
\`\`\`

Two histories landed on the tall pipe at full speed on 7122. The selected
short jump (A7095–7108) reaches X1275.9375/Y64 with camera 1153. It then
falls beside the source pipe on 7145 to X1332.4375/Y136, raw speed 0,
camera 1211 and pointer 47/0. That contact falls below the pipe lip and
cannot reach the entry window with the measured recovery. A longer
jump (A7095–7115) lands on the source pipe on 7145 at X1333.4375/Y128
at raw 40, still with 47/0. Its continuous run carries the camera to
1218 on 7148, installs 66/8 on 7149 and touches the pipe's Piranha.
The observed block route carried all its horizontal gain to the source
pipe approach. Neither height supplies a qualifying entry.

The original-start upper movie completed 7045 updates in pinned FCEUX.
All 456 common byte comparisons matched across the 24 observed frames
in the original verification definition. The verification covers the
upper route through 7045. The first- and tall-pipe continuations have
native evidence through their separate horizons.

## First-bump recovery with more separation

The transferred control starts preparing to face left on 6772. Its
jump accepts on 6774, and at the first wall it has X466.8125/Y126 and
raw 0 on 6785. During the following camera hold, it reaches
X477.4375 on 6800 while the camera remains 355. Full speed returns on
6812. The 4-2 source-pipe approach preserves the resulting integer
separation of 122. A compatible increase could move the late collision
deeper into the source pipe before the pointer changes. This pilot
tests whether a different first-bump contact height, earlier launch or
recovery facing carries more separation into the upper route.

Use the exact transferred control from branch 6771 through 6836. Try
fresh A 6773–6775, preceded by one or two Left+B updates where both
fit within the branch, and coast without a direction for 0, 2, 4 or 6
initial jump frames. Switch to Right+B+A until A release on 6788–6793.
Every protocol then runs right, optionally with the donor's Left+B
on 6803 and fresh Right+B+A on 6804–6806. This yields 240 specified
histories and the automatic imported baseline, with 240 distinct
movies because one history is the exact baseline. One additional
restoration check runs no new history. The cap is 22,501 native
updates and 4,820 context snapshots. Compare live, grounded speed 40
states on 6836 by progress and camera separation. A seed must reach
separation of at least 124 integer pixels and trail the imported
control by at most 3px to warrant recreating the upper departure with
this phase. No earlier entry is implied by a larger offset alone.

\`\`\`sh
python3 experiments/E071-four-two-one-bump/recover.py
python3 scripts/try_inputs_v3.py --config local/experiments/E071/generated/first-bump-recovery.json \
  --movie experiments/E071-four-two-one-bump/candidates/transferred-control.fm2 \
  --out local/experiments/E071/first-bump-recovery-001
\`\`\`

The first-bump recovery completed 241 logical episodes and one restoration
replay. The fast variant gave 0.4375px more X at 6836 but moved the camera
1px farther right, reducing separation from 122.9375 to 122.375. The
imported control retained the greatest fractional separation among
grounded, live, full-speed states. No member met the 124px continuation
gate. This bounds the tested first-contact and recovery schedules.

The upper route keeps its 44px position lead over R000 at the 7045
checkpoint. Its known fast continuation still lacks enough camera offset
for the source pipe. E017 remains the usable early wrong warp, beginning
playable 8-1 at 7933, tied with R000. With E017's existing warp-room
traversal, an E071 source entry would need to happen by 7159 to put the
World 8 pipe at or before 7710. Neither E071 source approach made a
correct pipe entry. This experiment establishes a distinct full-speed
route through the middle of 4-2. It measures no earlier playable 8-1
or full-run finish.

The selected full-format movies in [candidates](candidates/) retain
the original R000 start and an inherited suffix after each experiment's
horizon. [The compact evidence](evidence.json) and [catalog check](catalog.py)
verify the selected hashes, native event counts and calibrated FCEUX
comparison. Full traces, unselected movies and failed paths are local.
