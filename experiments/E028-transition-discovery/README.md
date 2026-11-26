# E028 — Transition, camera and ending discovery

**250 explicit controller-input entries found a reproducible 8-3 flagpole base
clip, but no faster next section.** The clip reaches the ending directly at
14495/Y164, while the flag remains at Y48. Its clock243 produces three fireworks;
correct 8-4 control is15265, **42 frames later** than R000's15223. Original-start
pinned FCEUX confirms that ending and the decisive collision/force states.
R000 remains the 17,868-frame benchmark; no record was promoted.

This user-authorized discovery round explored two distinct locations: 8-3's
final staircase/flag/castle transition, and 1-1's bonus-room falling entrance and
raised ledge. It deliberately retained unusual slower states and followed the
8-3 state through an actual clip and full ending. All gameplay interventions
are controller inputs, including intact simultaneous Left+Right. There are no
RAM/register, ROM, emulator, or shared-tool changes.

## Defined bounds and actual counts

Initial allowance192; conditional follow-up allowance512 after an observed
useful or unusual state and a separately committed finite plan. Actual usage:
**105 initial +145 conditional =250 entries**, representing242 distinct movies
across families. Seven entries have R000 inputs; two other changed movies recur
as mechanism controls. Controls and repeats listed in the configs are included
in250. Automatic direct/restored baseline checks in the harness and observer
are separate read-only verification runs.

| Family | Entries | Branch / horizon | Correct next-section result |
| --- | ---: | --- | --- |
| Flag height | 32 initial | 14425 /15300 | 17 at15223 including two R000 controls; one at15244;14 not reached |
| Base approach | 49 conditional | 14437 /15500 | 13 at15223 including noop;24 at15244;12 not reached |
| Fractional phase | 41 conditional | 14437 /15500 | 13 at15223 including noop;12 at15244;16 not reached |
| Retained force | 17 conditional | 14437 /15500 | R000 at15223; one ordinary flag at15244; two actual clips at15265;13 not reached |
| Clock wait | 38 conditional | 14437 /15500 | R000 at15223; known clip control at15265; one ordinary flag at15286;35 not reached |
| Bonus-room approach | 73 initial | 655 /2600 | R000 at1-2 frame2486; all72 changed entries not reached |

“Not reached” means only within the declared horizon and inherited continuation.
It is not an impossibility result. No changed candidate reached an earlier
correct next-section target. All trials, including failures and controls, are
recorded in `trial-outcomes.csv`; `findings.json` records family counts, target
histograms, run commits and artifact hashes.

Parent movie: `movies/reference/happylee-smb-warps-1715M.fm2`, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
Each generator pins this parent, reconstructs explicit complete masks, validates
the bounded harness config, and checks distinct movie counts. No Start/Select
is introduced. Original reset, controller2 and all rows outside the stated
edits remain inherited. The flag target requires world7/level3, mode1/task3,
engine8, castle area3 and player page0; bonus target requires world0/level1,
mode1/task3, engine8, underground area2 and page0.

The exact pre-execution plans remain in the generators/configs and
`FLAG_CLIP.md`, `FLAG_FRACTION.md`, `FLAG_FORCE.md`, `FLAG_CLOCK.md`, and
`BONUS_ROOM.md`. The initial flag32 edits only A on14426–14474: noop,
no-final-jump, and starts14427/31/35/39/41/43 × holds1/4/8/16/32. Its14441/32
anchor equals R000, giving31 distinct movies. Later plans were committed and
released by root before changed trials; root managed all Git and serial FCEUX.

## Why the flag clip first failed, and what made it work

R000's final jump contacts the pole at14489/Y17 with clock244. Merely lowering
that contact toY160 does not shorten the ending: `FlagpoleSlide` stops forced
Down atY158, but `FlagpoleRoutine` only finishes at MarioY162 or flagY170.
The Y160 candidate therefore waits for the flag, just like the high contact.

The fractional phase family produces deep base contact instead: in
`brake-14480-n3-c14489`, Mario crosses Y161 while still just left of the base,
then first collides atY165 on14489. Collision ejections place him inside the
base, and the foot-landing branch grounds him atY176 on14492. This is a real
new reachable setup, but LR+A on14493 produces raw horizontal speed0; another
side collision ejects him left, so the jump misses the pole.

The decisive difference is retained horizontal force. This failed candidate
has force224 before takeoff, then16 after subtracting friction208: no borrow,
so raw speed remains0. In `cap-right-01`, one earlier Right input while at the
speed cap changes the eventual force to196. The same LR+A subtraction borrows,
producing raw speed255 (-1). `ImpedePlayerMove` then skips the left ejection
because raw speed is negative. Mario stays aligned, reaches the pole atY164
on14495, and the flag routine changes directly to engine5 in that frame.

FCEUX instruction hooks confirm the foot landing, friction values, ejection
branch and flag finish. The input change is not a RAM manipulation: capped
Right preserves raw speed40 while advancing fractional force. `cap-right-10`
also makes the actual clip and has the same next-section timing.

## Full ending cost and the clock-wait boundary

| Event | R000 | Actual clip243 | Difference |
| --- | ---: | ---: | ---: |
| First logged engine5 | 14550 | 14495 | 55 earlier |
| Castle timer conversion starts | 14662 | 14643 | 19 earlier |
| Timer conversion ends | 14907 | 14887 | 20 earlier |
| Final castle-delay task starts | 14939 | 14984 | 45 later |
| Correct playable 8-4 | 15223 | 15265 | 42 later |

The early engine change is not a55-frame usable ending gain. Post-contact
movement consumes much of it. Three fireworks further extend the ending;
fireworks value255 in R000 is the no-fireworks sentinel, not255 explosions.

Clock244 decrements to243 at14490. With gameplay still active, the next tick
to242 is14514. The clock38 family tries delays18–26 before the base jump,
using neutral, Right, LR, and alternating LR/Right waits. Neutral or Right
push Mario from X86.25 to82.25 in four frames. LR suppresses that large ejection,
but settles at raw speed-2 and drifts about0.125 pixels per frame, losing pole
alignment. No new wait preserves the successful direct ending. The sole
completed new case, `wait-right-24`, reaches an ordinary flag and8-4 at15286.
These observations are native; the already successful clip itself has the
full original-start cross-core replay.

Two read-only bounds explain why a generic upstream delay is parked:

- After14437, X3285.4375. First base-foot overlap requires X≥3412 before the
  response. At the demonstrated cap40 (2.5 pixels/frame), this takes at least
  51 frames, making earliest deep contact14488. The demonstrated six-frame
  contact/ground/jump/shaft sequence cannot finish before14494, after the
  clock244 window. This bound applies to this starting state, speed cap and
  contact sequence, not every possible route or mechanic.
- Translating the successful clip20 frames later to clock242 consumes its
  19-frame actual castle-entry benefit. One fewer timer point predicts the
  final castle-delay task only about one frame ahead of R000, in the same
  21-frame timer bucket. An independent source/phase audit places the earlier
  bucket near14929 versus R000's14939, requiring roughly nine additional
  frames beyond a perfect translated setup. This is a calculation, not a
  tested delayed movie. No affordable extra path saving was observed.

Reopen this line if a new route reaches the base earlier, changes the six-frame
contact sequence, or preserves a faster post-contact path. Retain the force
and collision states as useful setups without treating this fixed family as
a universal exclusion.

## Bonus-room discovery and separate reconnaissance

The bonus73 family changes the falling entrance and first ledge jump at656–706,
well before E012's already closed late side-pipe grid. Initial Left durations
0/3/8/16/24/32 precede Right+B, crossed with jump689/690/691/692 and A holds6/10/14.

Immediate Right lands at689/X46.3125 instead of R000's37.375, an8.9375-pixel
local lead. The next jump hits the raised ledge before clearing its side and
loses speed. By720 this candidate is X57/Y128 with raw speed8. Longer initial
Left holds hit a solid wall rather than revealing a left-screen clamp benefit.
No changed entry preserved a useful lead through this ledge or the next-level
score. The forward candidate's41 observed frames and46 shared fields match
original-start FCEUX exactly. This does not exclude a different route or
separately justified ledge contact mechanism.

A read-only unchanged-R000 reconnaissance also inspected8-4 water16719–17589.
All five whirlpool records and Whirlpool_Flag stayed zero. No changed input
family was run for this absent object mechanism. Its local manifest and trace
are in `local/experiments/E028/recon-water-001/`.

## Selected evidence and reproducibility

| Selected movie | Why retained | Original-start FCEUX comparison |
| --- | --- | --- |
| `candidates/deep-contact.fm2` | Deep base landing and failed force224 takeoff | 28 frames ×46 fields, exact |
| `candidates/base-clip-243.fm2` | Actual base clip, full ending and42-frame loss | 823 frames ×46 fields, exact |
| `candidates/bonus-forward.fm2` | Faster landing loses lead to ledge collision | 41 frames ×46 fields, exact |

`selected.json` pins each movie and source trial. `evidence.csv` contains selected
state windows and ending-event changes; `instruction-evidence.csv` retains
small decisive hook windows. `findings.json` hashes these and the ignored full
run/observer/verification artifacts. Native observation checks full savestate
restoration and repeated baseline trace/RAM equality. FCEUX is pinned2.8.0,
PAL0/NewPPU0; its read-only playback starts from the original movie reset.
These selected comparisons do not independently verify every negative trial.

`observe.py`/`observe.lua` adapt the E018 fixed-input observer to add ending,
clock and parser states missing from the bounded harness. `replay.py` and
`replay.lua` add read-only instruction hooks for already tested movies. Root
serializes those FCEUX launches. Trial dumps and screenshots are ignored local
artifacts; there are no ROMs, binaries, savestates or videos in this bundle.

```sh
python3 experiments/E028-transition-discovery/check_bundle.py
# Requires the ignored completed run artifacts; performs no gameplay trials:
python3 experiments/E028-transition-discovery/collect.py
# Root serializes original-start FCEUX replays into new directories:
python3 experiments/E028-transition-discovery/replay.py base-clip-243 --out local/experiments/E028/verify-clip243-new
```
