# E378 · Rebound from the ceiling before the first 4-2 gap

E366 and E370 start the upper gap with A released. E375 rules out the
late ordinary falls, and E373 rules out the plain east-bank return.
A fresh running jump from the west upper shelf can bump the Y80
ceiling, then approach the gap while already falling. This could
create a deep X480 contact before the ordinary earliest frame 6787.

R000 is the parent. An ordinary carry pass reaches X564.125 at raw
speed 40 with at least 132 integer camera pixels on 6843. A qualifying
movie must enter the intended 47/0 source pipe by 7160, keep that
destination during descent, enter the World 8 pipe by 7710 and
reach playable 8-1 by 7912. Check the original-start calibrated
displayed axe and ending to score a faster run.

## Starting movie and predicted sequence

Use the pinned E128 `upper-shelf-run.fm2`, SHA-256
`fa025e7518acd7217528d5b89d848c92e4a011c96124c54e623fd37b6cd3913d`,
and its local original-start `fceux-upper-shelf-001` trace. The earliest
branch is 6762 at X413.0625/Y112, camera X301, raw and cached 40,
force 172, right facing and movement. The primary sequence retains
the next Right+B update to reach X415.5625/Y112 at camera X303 with
force 144 on 6763. Verify the loaded Y80 brick and Y144 banks, the
original mask and cleared bounce timer before changing inputs.

Use Right+B+A on **6764–6771**, Left+B on **6783–6784**, and Right+B
on the unspecified rows through 6785. Source arithmetic predicts a
small-player head bump at X432/Y80 on 6771, with Mario at Y76. Check
the original brick's temporary `0x23` tile, active block slot,
original row and column, and the bounce writes that give vertical
speed zero. The resulting shallow rebound projects X467.875/Y114
on 6784, with both feet over air, followed by pre-correction
X470.3125/Y118 on 6785. A confirmed west correction should leave
X469.3125, raw zero, cache 39 and camera X358. The distinct primary
recovery uses Left+B on 6786 and B alone on 6787–6788. It projects
two eastward feet and X470.25/Y128 at the same camera on 6788,
two updates earlier than E344's strongest early Y128 support.
These are pretrial projections.

## Bounded controller and carry checks

1. Verify `PlayerHeadCollision`, `BumpBlock`, `JumpSwimSub`,
   `DoFootCheck`, `DoPlayerSideCheck` and `ImpedePlayerMove` in
   the verified source. Use the native harness from 6762 to compare
   fresh A on 6763–6765, held for 7–9 updates. Allow no brake, one
   Left+B on 6783 or 6784, or two Left+B on 6782–6783 or 6783–6784.
   Keep Right+B otherwise. Observe through 6790, including the exact
   primary recovery and the unchanged direct and restored controls.
   Allow at most 46 changed histories and 9,000 native advances.
   Preserve both controller ports outside these intended controller
   1 changes and keep all original commands.
2. Require the actual Y80 brick bump with its matching block slot,
   a live shallow fall inside X461–467.9375, and a real X480
   correction with the source destination intact. Stop a branch on
   a different ceiling or slot, an ordinary Y112 landing, or contact
   too late to improve the earlier carry. Check the primary contact
   and subsequent floor against the pretrial sequence. Confirm the
   exact geometry and timing before testing any continued route.
3. Keep at most four distinct observed useful contact or floor starts.
   Compare their exact ordinary shelf motion through 6843 with E363,
   allowing its normal grounded and airborne button choices and
   scoring actual camera and pace together. Verify the fixed controls
   and loaded tiles. Treat new mutable contacts that change the
   modeled terrain as separate evidence. Limit each carry to 12
   million model advances and 450,000 states per layer. A verified
   combined pass earns up to four native controller replays through
   6843 with at most 18,000 advances and one independent power-on
   FCEUX confirmation. Keep the strongest diagnostic from original
   start if the rebound changes the wall contact but the carry fails.
   Only a real 6843 pass earns the source-latch, World 8, 8-1 and
   calibrated displayed-axe timing checks.

Keep raw observations and unselected movies in `local/experiments/E378/`.
