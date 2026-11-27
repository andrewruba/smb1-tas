# E061 — Enter the final 8-2 staircase from below

Parent record R000,17,868 displayed frames. E060's attributed startup-adapted
donor demonstrates a different ending route: enter the lower floor atY192,
move through the solid terrain, then jump into the pole atY166 to skip both
flag slide and castle walk. Its enemy is an upstream entry aid, not a necessary
actor near the flag. This experiment tests direct falling entry at8-2's final
staircase, avoiding the baseline Bullet Bill waiting route.

## Hypothesis and objective

The last32px pit spans3264–3295. From3296 onward, stair columns contain solid
metatiles atY80–192 and floor at208/224. This supplies the ceiling for E060's
small head-bonk/foot-ejection corrections; the far floor after the earlier
cannon lacks that ceiling. A descending approach can potentially make its
first wall/foot contact atY188–196, retain right-foot overlap after the first
one-pixel ejection, and then use negative-speed facing and fresh jumps to enter
the lower floor. The ordinary baseline has already completed its paratroopa
stomp by the selected branch.

Source facts: small right-foot offset+12 and right-side offset+13 put the
critical player positions at3284 and3283 respectively. `DoFootCheck` and
`LandPlyr` (prg.asm11180–11233) distinguish lower landing from an invalid-foot
ejection; `ImpedePlayerMove` (11547–11589) uses direction and signed speed.
Head collision (11152–11179) limits the donor's ratchet jumps. These facts do
not establish that the proposed approach is reachable. Retained E016 contacts
reachY193 atX3282.3125 on12332 and subsequently fall, motivating a later first
contact with remaining rightward movement, not repeated wall pushing.

The first gate is a living groundedY192 contact nearX3283+, preserving its
exact fraction, direction and velocity. Penetrating support requiresX≥3284;
sufficient overlap for the small head probe to bonk the stair requiresX≥3288;
sustained interior support requiresX≥3296 and consecutive groundedY192 samples.
These are setup diagnostics, not time savings. A contact that disappears next
frame remains available for a separately defined repair.

The complete objective is correct8-3 readiness before13122, followed by
original-start FCEUX and a calibrated finish before17868. E050's same-path,
loaded-star, clock339 timing gives a conditional shaft deadline12455 and
predicted earlier8-3 readiness13101. A different clock/ending state must be
measured independently. A contact around12320–12340 leaves roughly115updates
before that deadline; the remaining horizontal distance alone is about65
full-speed updates. This is an optimistic feasibility margin, not a score.

## Reproduction and bounded pilot

Parent is the untouched R000 FM2. Branch12273 consumes that original prefix.
`generate.py` defines exactly160 policies: brake begins12287/12289/12291/12293/
12295, using Left+B or Left+Right+B for4/6/8/10 updates; B-only coasting follows;
Right+B approach begins12312/12314/12316/12318. Right+B fills12274 through the
brake. No fresh jump is added in this initial contact experiment. Both opposite
directions remain legal and all other rows, commands and controller2 are intact.

The inclusive horizon is12380. Native V3 captures all107 post-branch RAM samples
per logical episode, named contact milestones and short event context. It
includes an automatic unchanged baseline and independent restored replay
control. Maximum161 episodes and30000 emulated updates, no continuations,
no random seeds or RAM/ROM/register edits. `definition.json` freezes source,
parent, config and toolchain hashes before execution. Runtime is the verified
nesl/QuickNES runner with the pinned Japan/USA PRG0 ROM. Native findings require
independent original-start FCEUX evidence before being treated as verified.

```sh
python3 experiments/E061-underfloor-stair-route/generate.py --check
python3 scripts/try_inputs_v3.py --config experiments/E061-underfloor-stair-route/pilot.json --check
python3 scripts/try_inputs_v3.py --config experiments/E061-underfloor-stair-route/pilot.json --out local/experiments/E061/pilot-001
```

Run only after committing this definition. Keep complete dumps in ignored
local output and retain selected FM2s plus small state evidence here. A wider
family, ratchet recovery, flag approach or suffix repair needs its own committed
definition. Any negative result closes only these160 contact policies.

## Results and conclusion

The initial160 changed histories and automatic baseline completed29607 native
updates, with107 independent baseline replay comparisons. No declared lower
support milestone occurred. Every changed policy hit the staircase first at
Y116–140 on12297–12304, lost horizontal speed, and later reached at most
X3282.9375 in the usefulY188–207 window. That remains1.0625px short of the
right-foot threshold. All160 finish below the playfield (Yhigh2), despite
engine8 remaining set; they are not surviving continuation states. Small
selected RAM and per-policy first-contact results are in `evidence/pilot.json`.
This native-only result closes the declared family, not the proposed route.

### Earlier braking follow-up, defined before execution

The first family collided while still high. Genuine Left braking earlier in
the airborne approach can instead change the location and departure time from
the preceding isolated column, then restore positive speed before the lower
first contact. Simultaneous Left+Right did not brake the measured airborne
states; its observed slowdown was the later grounded walking-cap selection.
The follow-up uses Left+B rather than assuming LR supplies airborne braking.

`generate_early.py` defines starts12274/12276/12278/12280/12282, Left+B holds
12/14/16/18/20/22 updates, and Right+B approach12300/12302/12304/12306/12308.
Only nonoverlapping combinations are included, with B-only between brake and
approach. The original prefix, no-jump constraint and four diagnostic milestones
remain. The horizon extends to12410 to retain delayed contacts. A support
event alone does not establish head-bonk overlap or the later ending payoff.
`definition-early.json` pins this separately generated finite family and the
completed pilot evidence before any follow-up playback.

```sh
python3 experiments/E061-underfloor-stair-route/generate_early.py --check
python3 scripts/try_inputs_v3.py --config experiments/E061-underfloor-stair-route/early.json --check
python3 scripts/try_inputs_v3.py --config experiments/E061-underfloor-stair-route/early.json --out local/experiments/E061/early-001
```

No section or full-run timing gain has been measured; no record promoted.

### Follow-up results and bounded conclusion

All146 early-braking policies completed, for147 logical episodes and32549
updates with137 restoration comparisons. First contact moved down toY128–172,
demonstrating the intended trajectory change, but none reachedY192 support or
the interior gate. The deepest first contact is
`left-12278-n22-r12308`: frame12313, X3283.1875/Y172 after ejection. Twenty-five
policies briefly land atY128/144/160, then lose support. None of these is lower
floor entry.

At collision-eligible Y188–206, the best X remains3282.9375. The slightly larger
X3283.375 appears atY207, where player background checks are skipped; it is not
progress through the foot-contact gate. Every changed history ends below the
playfield atYhigh3, still with engine8. This distinction prevents false survival
claims from the engine byte alone.

Across both families:306 changed policies,308 logical episodes,62156 native
updates and244 restoration comparisons. No ratchet continuation was run because
no lower-floor checkpoint qualified. Neither family reached the intended first
wall contact atY192–196 with useful forward speed. This closes only these finite
no-jump approach schedules. A different departure, lower bounce or contact
interaction remains outside their bounds; any next family must specify how it
changes that measured first-contact condition. Do not simply continue the
ejected low-speed suffixes. No FCEUX replay or full-run timing claim is made for
these native-only unsuccessful policies.

`evidence/early.json` retains the second result and exact selected RAM.
`python3 experiments/E061-underfloor-stair-route/check_evidence.py` reconstructs
both per-episode summaries and checks every archived output/candidate hash plus
the42 retained complete RAM samples. Definition checks and progress metadata
do not replace successful original-start gameplay/timing verification.
