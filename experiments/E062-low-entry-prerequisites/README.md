# E062 — Lower-floor entry prerequisites

This read-only follow-up asks what must change before another underfloor-route
search is justified. Parent record R000 remains at 17,868 displayed frames.
E060 verifies a slow upward enemy bounce followed by lower-floor entry; E061's
306 ordinary approach policies never obtain the required support. These are
different contact conditions, not evidence that all lower-floor routes fail.

## Frozen scope and objective

Three bounded audits use only existing source, movies and observations:

1. **Contact:** compare E060's adapted donor frames4060–4088 with R000's
   isolated-column approach at12310–12318. Derive a conditional first-contact
   displacement bound for a terminal-speed fall at the final8-2 staircase.
   Check movement-direction assignment before collision as well as the foot,
   side and head branches. A transient ground flag after ejection must not be
   called retained interior support.
2. **Terrain:** inspect the lower4-1 departure at5132 and8-1's final broken
   staircase, including the actual ceiling and gap geometry. Source-predicted
   trajectories must remain distinct from observed controller histories.
3. **Actor:** inspect the independently replayed E015 rightward final-paratroopa
   demotion and its later fall. Check whether a low stop, right kick and ordinary
   chase can supply the needed actor at the final32px gap. Preserve the
   distinction between post-update enemy position and collision-time position.

Each arm owns a small README, evidence file and read-only checker. Its evidence
pins source and original archives by SHA256 and reconstructs selected states
and arithmetic. The package allocates **zero new input histories, emulator
updates, search policies or gameplay replays**. Local traces and ROMs stay in
ignored storage. Controllers, RAM, ROM, registers and emulator state are not
modified by these checks. No new reusable harness tool is needed.

The immediate output is a precise prerequisite for a different interaction,
or a scoped reason not to launch another steering grid. The eventual score
remains a correct next-section arrival before R000 (8-3 baseline13122), followed
by an original-start pinned FCEUX finish before17868. E050's shaft deadline12455
is conditional on the same loaded-star/clock339 path; it is not a general
ending formula. No timing saving can be inferred from an offline contact bound.

The initial commit defines this scope before collecting the final evidence.
No gameplay is authorized by this definition. A new contact or transport
experiment requires its own finite controller-input definition and horizon.

## Results

The [contact audit](contact/README.md) identifies the donor's decisive slow
descent through invalid foot-contact heights. Under the stated ordinary
terminal-fall assumptions, the final-stair approach cannot reach its head-bonk
threshold before landing. Positive horizontal speed also rewrites moving
direction to right before collision; a positive-speed/left-moving-direction
state cannot simply be granted to bypass the first impediment. This is a
conditional source bound, not an exhaustive controller search.

The [terrain audit](terrain/README.md) retains actual departure states and
loaded columns in 1-1, 4-1 and 8-1. The proposed 4-1 floor lacks the immediate
head-bonk ceiling. The broken 8-1 steps have that ceiling but no demonstrated
low approach or nearby low enemy bounce. Neither observation establishes a
supported new input family.

The [actor audit](actor/README.md) verifies that E015's right-demoted Koopa
falls before the isolated column, reaching at most X3231.5 in its retained
Y194–224 window. A right kick must occur to the actor's left; the intervening
island then removes the speed needed to follow the faster shell. Even granting
an uninterrupted equal-position kick, reaching the final stair consumes the
entire optimistic horizontal recontact allowance. A low actor near the final
gap, or a different contact/transport interaction, remains unestablished.

These findings close the specified prerequisite proposals without running
another steering grid. They do not rule out all underfloor entries or enemy
routes. A new proposal must alter the vertical contact near the wall, provide
a more useful actor position, or demonstrate a different collision bypass.
No new input history, emulator update, section timing or record promotion is
added; R000 remains the only record.

Run the combined read-only checks from the repository root:

```sh
python3 experiments/E062-low-entry-prerequisites/check.py
python3 scripts/update_progress.py --check
```

`definition.json` pins the completed audit package, whose arm evidence pins
the original local sources. The ignored archives are needed to reproduce the
checks. Passing metadata and source checks does not replace gameplay replay
or calibrated timing evidence.
