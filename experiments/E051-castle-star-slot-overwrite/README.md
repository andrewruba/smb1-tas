# E051 — missing pole flag through castle-star slot fallback

## Hypothesis and objective

Parent record is R000, the unchanged original-start input movie
`movies/reference/happylee-smb-warps-1715M.fm2`, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
The active goal seeks a new game interaction or route, rather than a wider
ordinary optimization grid. All gameplay must use controller inputs only.

`CastleObject` selects the first free ordinary enemy slot, but falls back to
slot 5 when slots 0–4 are occupied. That can replace the pole flag with the
castle star. `FlagpoleSlide` explicitly advances engine 4 to 5 when slot 5 is
not the pole flag. This supplies a different ending transition, rather than
assuming the missing flag softlocks the game.

The narrow proposed payoff is a rising shaft grab at Y149–151. Without the
normal downward slide, forced Right climbing can retain that height until the
first side switch. At a suitable screen-edge wrap, the feet can enter the
invalid-foot collision path and immediately start the castle countdown. The
source review must establish each link; it does not establish an input setup.

Success means correct next-section control earlier than R000: 8-3 before
13122, or 4-2 before 6584. A section gain remains a candidate until the full
original-start movie improves the calibrated displayed finish in pinned FCEUX.
R000 remains 17,868 displayed frames. No candidate or promoted record exists.

## Defined prerequisite phase and bounds

This initial phase runs zero emulator episodes and changes no inputs. Its finite
scope is the pinned source's slot-5 creation/removal paths, five retained R000
flag endings, and E016's already retained 8-2 slot-routing histories. Inspect
source-controlled contact ordering and terrain around the two most plausible
flag endings, 4-1 and 8-2. Preserve exact source and evidence hashes.

Required gates before a controller pilot:

1. Demonstrate an affordable route to five occupied ordinary slots at castle-star
   creation, or another source-supported controller route to remove the pole flag.
2. Verify the missing-flag state preserves the proposed grab height through the
   first climbing switch, including head, foot and side collision ordering.
3. Account for star initialization, music, timer phase, fireworks and ordinary
   next-level loading. A diagnostic earlier collision is not a section saving.
4. Define and commit exact parent movie, branch, masks, finite trial count,
   observation windows and continuation horizon before executing that pilot.

The existing V2 bounded harness is preferred for any resulting pilot. It can
watch all enemy flags/IDs and engine/climb/ending state, retain full RAM at named
milestones and export complete original-start FM2s. No state injection, ROM
patches, partial-RAM reconstruction or RAM-equality search pruning is permitted.
Simultaneous opposite controller directions remain intact.

## Initial evidence and uncertainty

The [initial source audit](initial-source-audit/README.md) records how the
missing-flag branch emerged from a separate duplicate-star prerequisite check.
Its slot-5 appendix retains five pre-star snapshots: ordinary occupancy is
0, 2, 0, 3, 0 across the five baseline flag endings. Neither a duplicate star
nor slot-5 replacement was observed. A second live star has no established
ordinary creation route in the audited area records.

The independent [height review](nofp-height-review/README.md) confirms the
source gate for Y149–159: climbable shaft feet skip the ordinary rounding and
impedance paths, while forced Right climbing preserves Y until the first
switch. The [payoff review](nofp-payoff-review/README.md) then finds a solid
stair-foot collision before either side probe. With incoming moving direction
1, that collision can start the castle countdown on contact frame C+24.

| Conditional pre-overwrite wrap | 4-1 | 8-2 |
| --- | ---: | ---: |
| Ideal contact lower bound | 5487 | 12427 |
| Ideal task-4 lower bound | 5882 | 12824 |
| Required task-4 boundary | 5914 | 12828 |
| Optimistic remaining margin | 32 frames | 4 frames |
| Latest no-firework contact in this window | 5517 | 12431 |

These are conditional source calculations. No history establishes the required
occupancy, contact and camera together. Actual construction costs, music and
survival still need observation. E050's ordinary bound excluded this changed
flag-object state. The simpler no-wrap version remains open in 4-1, with a
necessary clean contact deadline of 5434; its optimistic bound closes that
pre-overwrite variant in 8-2.

A later overwrite is separately interesting: one real slide update clears the
climb-switch timer. If a pending parser update then replaces the pole flag, the
switch can occur two updates after replacement. It requires five occupied slots
*after* the flag grab kills cannon Bills, plus an already pending castle parse;
these are additional prerequisites, not freely selectable timing parameters.

The ordinary 4-1 alternative pole-removal audit finds no cheaper late item or
collision trigger. The last item block is at X2368, at least 864 pixels behind
the minimum flag-load camera. The nearby X3520 block is coin-only. This is a
bounded writer/terrain result; it does not close new enemy-retention mechanisms.

Recheck pinned source/evidence, 272 retained state values, seven terrain columns,
the conditional timing arithmetic and calibration evidence without emulating:

```sh
python3 experiments/E051-castle-star-slot-overwrite/check_evidence.py
```

Compact source/retained-state findings belong here. Exhaustive trial output,
full traces and any local video or savestate belong under `local/experiments/E051/`.
Each gameplay definition names an immutable setup/configuration commit.

## First controller experiment: staircase transfer failed

The [defined calibration](staircase-calibration/README.md) ran from clean commit
`19b4669`: one new P1 history transplanted the attributed donor's 4-1 controls
after R000's valid 4-1 entry. Its 2,419 assigned input rows contain 1,740 masks
that differ from the original. It completed two logical episodes and one
restoration control, using 11,238 updates and 2,419 full-RAM comparisons.

The changed history first enters death engine 11 at frame 4292 and never
establishes the intended high staircase. Its first ten movement states match
250 selected donor values, but full RAM differs. The failure's immediate
collision context was outside the trace windows, so its killer is unknown.
The later five-slot milestone at 6285 occurs after death, near X369 in a
restarted level; it is not the required castle-slot state.

[Compact results](staircase-calibration/evidence/README.md) and the complete
failed movie are retained. No native repair follows from this result. A separate
canonical-FCEUX diagnostic uses the donor's actual original-start prefix rather
than assuming its staircase can be transferred to another state. This is a
reachability fixture, not an R000 timing candidate.

## Canonical donor waiting: five slots reached, castle gate not reached

The [four fixed FCEUX replays](donor-wait-pilot/README.md) completed from clean
commit `bd110e9`: one unchanged control and three neutral waits after the actual
donor staircase state. All 37,600 completed frames, 8,532 snapshots and 2,739
historical full-RAM pairs pass. These are separate from the native transplant.

Each changed movie reaches Lakitu plus four Spinies at 7624 and keeps that
five-slot state while alive through 7696. Mario then dies at 7697, before the
pole or castle star loads. The newest Spiny lands on his stair. All three waits
share the same RAM through 7853, so merely waiting longer repeats the failure.

This establishes the first controller-reachable five-slot waiting state, not
the required five slots at castle allocation. The separately defined
[retention pilot](donor-retention-pilot/README.md) adds exactly one 24-frame A
pulse before the observed contact, with two fixed release times.

Both retention histories also completed in pinned FCEUX from clean commit
`1a82b10`: 19,600 frames, 5,066 RAM snapshots and 840 historical prefix pairs.
The jump moves Mario upward into the stair Spiny: death begins at 7689, eight
frames earlier than in the neutral waits. The intended later slot replacement
never occurs in the original attempt. No pole/star loading or missing-flag
handoff is observed before death.

## Bounded conclusion and reopening condition

The six changed histories produce no timing gain. E051 totals 68,438 emulated
updates: 11,238 in the native calibration and 57,200 across six canonical
FCEUX replays. The latter retain 13,598 RAM snapshots and verify 3,579 historical
RAM pairs. [Results](results.csv) keep unmeasured timing fields blank.

The useful finding is a controller-reachable five-slot waiting state and the
source-positive missing-flag transition that it might eventually enable. The
tested controls do not retain those slots through castle creation, and their
long waits are not affordable R000 timing candidates. Reopen with a concrete
survival/retention route or a cheaper late object source, then measure the
complete ending. These bounded failures do not prove the mechanism impossible.

The [harness review](../../docs/HARNESS_REVIEW.md) records the next testing
improvements: bounded failure context, explicit attempt context and shared-input
prefix gates. Original V2 tooling remains unchanged. R000 is still the sole
promoted record, at 17,868 displayed frames.
