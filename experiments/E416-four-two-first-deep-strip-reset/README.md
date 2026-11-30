# E416 · Enter the second 4-2 hold on a descending foot probe

This experiment uses original single-player NES Super Mario Bros.,
ordinary FM2 controller inputs and read-only emulator observations.
R000 finishes on displayed axe frame 17,868. E311 reaches the
correct source pipe on 7161, the World 8 pipe on 7711 and playable
8-1 on 7933. A candidate must reach source destination 47/0 by
7160, the World 8 pipe by 7710 and playable 8-1 by 7912. Verify a
faster displayed axe in the calibrated original-start replay.

## Starting state and hypothesis

Use E130's [fast descent](../E130-four-two-shelf-descent/candidates/fast-descent.fm2)
through 6921 at X810.5625/Y176, raw speed +40, camera X698 and
side timer zero. The [earlier thin-strip movie](../E130-four-two-shelf-descent/candidates/earlier-thin-strip.fm2)
is the geometry control. On 6939 it is at X855.4375/Y118, raw
+40, camera X743 and timer zero. Its first descending deep right
foot on 6940 ejects it west to X856.9375/Y118 and starts a hold
at camera X745, raw zero and timer 16. Eight inward corrections
then reach X864.875/Y134 on 6948. It gains enough forward pace by
6982, with X916.8125 at raw +40. The last held update on 6963 is
X876.75, 1/4 pixel short of the required X877 at camera X745.

E382 ends 1/8 pixel short after a different opening that starts
the continuous hold on an ascending side probe. E224 exhausts
the measured 6940/Y118 recovery roots at camera X745. E340 tests
24 selected measured roots. E130's edge archives also show first
descending foot stops on 6938 and 6939. Compare the geometry of
those openings across the existing dry profiles. An extra inward
contact or a final reset at a deeper position relative to its
camera could leave enough time to acquire the missing integer
camera pixel and resume running.

## Bounded comparison

1. Authenticate the two E130 movies and their local FCEUX 2.8.0
   receipts `fceux-fast-descent-001` and `fceux-earlier-thin-strip-001`
   against `toolchain.json`. Check the E382 loaded terrain and
   preceding brick column, E383's actor and pace bounds, and the
   verified PRG0 movement, scroll, head, feet, side and timer
   branches. Reproduce the control's first reset, eight inward
   corrections, last held pose and bridge pace. Check the first
   deep row in the existing E130 edge and E340 observations. A
   diagnostic control mismatch ends the comparison.
2. Reuse E382's 693 dated dry profiles from fresh A on 6922–6928,
   all three dry jump classes and continuous holds up to 35
   updates. In the geometric screen, grant cap-bounded approach
   X, preserving the minimum camera allowed by ordinary unheld
   scroll from the verified start. End a precontact branch at a
   head bump, shallow land, other support, actor contact or any
   earlier correction. Admit only a first actual horizontal
   reset to the west on a descending deep X864-strip foot at
   Y117–127 on 6938–6942, with the stock zero-speed result and
   timer 16. Keep precise sixteenth-pixel X, camera, date and
   vertical probe sequence. Treat uncertain preceding contacts
   as separate coverage gaps if they cannot be represented.
3. Keep one continuous hold, use both feet before side probes,
   and honor remembered moving direction at raw zero. Grant up
   to two raw units of signed dry speed change per update through
   the contact band, the stock cap of 40, at most one signed
   correction per update, and a one-pixel east correction only
   from the admissible nonpositive raw speed and actual probe.
   Before the first useful inward response, account for the
   move left needed to change direction after the initial west
   reset. Once the feet pass Y127, east side corrections require
   integer X at least 862 for the left probe at X+2. Allow a
   branch to finish its hold without reaching that side if its
   remaining joint bound still permits it. As a necessary
   screen, use the ordered remaining probe dates to bound
   reachable X and grant the best 456/256 restart with force
   phase 255. Check both the last held update and X911.625, raw
   +40 and 132 integer camera pixels on 6982. Keep equal states
   only under a proven dominance rule. Use up to 40 million
   geometric or movement checks, 150,000 live states per layer
   and 120 seconds. Report completed launch/contact-date groups,
   remaining groups and each reason for excluded coverage.
4. A joint projection earns exact carry only if the contact is
   compatible with measured or controller-recoverable stock
   launch motion. Compare to E224 and E340 coverage using full
   modeled state and the same vertical sequence. Prioritize up
   to six distinct uncovered geometry groups. First recover
   matching archived native roots. For a new geometry, recover
   an actual prefix with exact stock movement from 6921 or use a
   bounded native scout focused on its reported preprobe X and
   vertical sample. Allow at most 18 million exact movements,
   160,000 live states per layer and 120 seconds, including the
   verified lower-floor movement and fixed dry arcs. Allow at
   most 384 changed native histories and 30,000 advances through
   6982, with unchanged and restored controls. Preserve each
   FM2 command, controller 2 and both simultaneous directional
   masks when selected. Pin at most two useful histories from
   the original start. Only a live joint pass on 6982 earns a
   separately bounded carry to the source and World 8 pipes.

The comparison fixes the E130 floor prefix, the first dry jump,
the 6938–6942 first deep stop window and one uninterrupted hold.
Shallow relands, new head bumps, later first resets and actor
interactions remain separate. Keep compact evidence here and
bulk observations under ignored `local/experiments/E416/`.

## Results

The [geometry screen](evidence-geometry.json) completes all 693
dated profiles in 1,382,223 checks. It finds 1,350 distinct first
stops and nine joint projections. Every projection uses a running
A11 jump on 6924, 6925 or 6926, first contacts at Y118 on 6940,
6941 or 6942, and starts its hold at camera X744, X745 or X746.
The best relaxed separation is 133.6875. That projection includes
the known E130 control, which measures 131.75 at the end of its hold.

The [exact comparison](evidence-exact.json) matches the pinned E130
controller trace for 19 updates through the first foot and 23 held
updates. It checks the six later camera/date groups from the 6921
floor, including all effective launch and steering masks in the fixed jump
profiles. The archive comparison finds 43 matching exact states in
the six groups, all on 6941 and all outside E224 and E340's selected
exact roots. The 21,124 distinct 6942 contacts have no matching
archive state.

| First reset | Camera X | Exact first contacts | Best held X | Gap to 132 |
| --- | ---: | ---: | ---: | ---: |
| 6941 | 744 | 12,830 | Below 875 | More than 1 pixel |
| 6941 | 745 | 9,048 | 876.75 on 6964 | 1/4 pixel |
| 6941 | 746 | 2,232 | 877.25 on 6964 | 3/4 pixel |
| 6942 | 744 | 12,331 | Below 875 | More than 1 pixel |
| 6942 | 745 | 7,093 | 876.75 on 6965 | 1/4 pixel |
| 6942 | 746 | 1,700 | 877.25 on 6965 | 3/4 pixel |

The combined 6942 carry hit the width limit on the first attempt.
The initial guard checked the layer after assembling it and reported
181,615 pending states. The completed carry separates the camera
columns and checks the cap before admitting each distinct state.
Before the last possible brick contact, it rejects only states whose
ordered relaxed contact and 456/256 restart bound falls below 131
held pixels. After the last contact, equal horizontal motion, camera,
timer and hop state have the same translation on the verified flat
floor, so the farthest X preserves both gates. The completed carry uses
1,918,297 opening, bound and carry checks and peaks at 51,811 states.
The two attempts use 3,507,851 checks in total.

At camera X745 both leading holds show raw speed 24 and a favorable
6982 position bound of X918.0 or X915.5. Neither has the required
camera separation. No native recovery or earlier source trial
qualified. The three projected 6940 camera groups were outside the
six selected exact comparisons. Their archived full-motion overlaps
below are relative to this catalog. E224 has 64 starting states in
its own comparison. The camera-X746 E340 overlap is its pinned E154
control.

| Archived 6940 cohort | Catalog states | Also in E224 | Selected in E340 |
| --- | ---: | ---: | ---: |
| Camera X744 | 4 | 0 | 0 |
| Camera X745 | 152 | 8 | 1 |
| Camera X746 | 50 | 0 | 1 |

The 6940 snapshots share the measured vertical signature and
relative collision dates with the later groups. Horizontal-state
containment across those dates remains unverified. The best verified
World 8 pipe entry stays at 7711. [Result rows](results.csv)

```sh
python3 -B experiments/E416-four-two-first-deep-strip-reset/first_deep.py \
  | diff -u experiments/E416-four-two-first-deep-strip-reset/evidence-geometry.json -
python3 -B experiments/E416-four-two-first-deep-strip-reset/exact.py \
  | diff -u experiments/E416-four-two-first-deep-strip-reset/evidence-exact.json -
```
