# E050 — measured 8-2 wait and ending payoff

Read-only review of retained E025/E013/E014 evidence and verified source. No new
emulator run, input history or direct-route experiment. `facts.json` pins the
inputs; `timeline.csv` retains the selected states and `terrain.csv` the loaded
late collision columns. Independently comparing E013's unchanged FCEUX baseline
with E025 gives **69,089 matching values** across1,171 frames and59 shared
movement/area/enemy fields. The detailed one-based ending chronology is therefore
supported by two existing captures.

## Actual approach and ending

| Event | Frame | Player X / Y | Camera / separation |
| --- | ---: | --- | --- |
| 8-2 control |10979|40 /176|0 /40|
| Lower Bill initializes / begins right flight |12224 /12225|3101.4375 /160 →3103.9375 /164|2989 →2991|
| Last raw40 frame before sustained slowdown |12274|3226.4375 /96|3114 /112.4375|
| First reaches X3248 |12283|3248.375 /87|3136 /112.375|
| First waiting-ledge ground |12287|3258.125 /96|3146 /112.125|
| Inside-step ground contacts |12317 /12339 /12361 /12383|Y192 /160 /112 /80|3158 /3169 /3169 /3176|
| Top stair ground |12396|3286.1875 /48|3176 /110.1875|
| First reaches X3296 |12405|3296.625 /48|3184 /112.625|
| Castle star first appears |12415|3313.25 /48|3201 /112.25|
| Final jump |12417|3316.6875 /43|3204 /112.6875|
| Raw40 restored |12458|3403.8125 /121|3291 /112.8125|
| Lower Bill bounce |12471|3436.3125 /173|3324 /112.3125|
| Flag attach, engine5 |12475|3449.3125 /165|3334 /115.3125|
| StarFlagTask2 |12476|3448.3125 /165|3334 /114.3125|
| Task3 / task4 |12815 /12847|Clock0; six-interval timer set at12847|Interval2 at set|
| Task5 / next-level selection |12955 /12956|—|—|
| Correct 8-3 control |13122|40 /176|0 /40|

The after-frame enemy state changes at **12471**: lower Bill slot0 goes from
ID51/state1 to state32, and Mario's vertical speed becomes−3. The projectile
timing prose in E013 calls12470 the baseline bounce frame, but both retained
trace files locate the changed enemy state on12471. No old evidence is edited.

This is already the full flagpole shortcut: task2 starts only **one frame after
attachment**. A screen-edge replacement must repay its own ending delay; it
cannot assume an ordinary126-frame castle walk remains to be removed.

From12274 to12458,184 updates advance only177.375px. Raw40 would cover460px,
so this stretch loses282.625px, equivalent to **113.05 full-speed frames**.
That comparison quantifies the available slowdown; it is not evidence that a
new full-speed trajectory can clear the broken stairs or attach correctly.
E013/E014's earlier-shot/slot variants fail the comparable8-3 target. A measured
direct comparator **does exist in E016 pace-control**, added here after the
force review identified the omitted source: its no-fireworks movie grabs at
12374/clock342,101 frames before R000, but starts8-3 at13185,63 frames later.
Pinned original-start FCEUX confirms that next-section result. Its ordinary
ending enters engine5 at12435 and walks to aboutX3555; it does not reproduce
R000's immediate castle-walk skip. E016's earliest tested pole12362/clock343
causes three fireworks and starts8-3 at13248. These measured controls establish
that the staircase loop can be removed; they do not establish an earlier
completed level. The E016 arm contains1,425 entries/1,415 distinct movie hashes.

## Exact next-boundary requirement

The observed interval reloads are12829,12850,12871,12892,12913,12934,12955.
R000 sets the star's six-interval timer at12847, then first decrements it12850.
Because NMI timer handling precedes gameplay, catching the preceding tick12829
requires task4 **by12828**, a **19-frame** local improvement. With the same
no-fireworks/music/loading path, this moves8-3 control from13122 to13101.
This is a conditional comparable-section gate, not a general formula for a
changed ending or changed startup phase.

The observed running clock is exactly
`400 - floor((frame - 10979)/24)` before the flag. Relevant ticks are12395→341,
12419→340,12443→339,12467→338. Flag handling precedes the timer update, so a
candidate's contact-clock calculation must use its pre-tick value on a tick.
Baseline task2→task3 takes338+1 updates; task3→task4 takes32, with no fireworks.

## Camera, castle loading and available surfaces

The pole column isX3456; ordinary attach placement is3449. The published
screen-edge switch requires camera≤3207. The castle star is atX3552, rendered
column222. E025 first records that column and ID49 on12415 atcamera3201;
previouscamera3199 has no star. With unchanged initialization and ordinary
monotone parsing, initial24 columns plus two columns per32 camera pixels makes
camera3200 necessary to start that column. Thus high-wrap camera3207 can load
the star, unlike the previously assessed8-3 geometry.

The late collision surfaces are:

- CannonX2800 top176; stairs2912–2991 rising192→128.
- Double cannonX3056, tops160/192, with continuous floor through3183.
- Stair columns3184(top192),3200(top176),3216(top160).
- Gap3232, step3248(top128), gaps3264/3280, top stair3296–3327(top80).
- Flat floor3328–3455, then the pole/base3456.

The four measured inside-step resets listed above are concrete possible
offset-building contacts, not proof they can produce the required offset fast
enough. Earlier surfaces include the first staircase atX272; X0–239 contains
only floor, so the generous20-update initial acceleration charge ending at
X66.25 is disjoint from ordinary side-contact construction.

Low wraps need this local geometry. Atcamera3200–3207 andY160, the first left
side probe is inside the stairs; it does not supply the right-collision ending
bit. Cameras3187–3197 instead leave the left probe empty and the right probe in
column3200, potentially providing that bit immediately—but they are below the
castle-star loading threshold. The force review owns the complete source
assessment of those alternatives and their subsequent walking delay.

## Optimistic payoff comparison

Using the reviewed E043 ordinary-motion cost argument, grant ideal terrain,
perfect facing/friction, no contact recovery difficulty and unchanged small-Mario
startup/timer phase. Required pre-grabX3446, initial acceleration loss23.75px,
and the minimum189px offset-construction loss give earliest high-grab frame
`10979 + ceil((3446−40+23.75+189)/2.5) = 12427`. Its clock is340. Even granting
an immediate usable wrapped collision after the62-frame high-grab sequence,
task4 is no earlier than **12862**,34 frames after the12828 gate.

The source review separately checks the faster low-grab variant; the high-grab
calculation alone does not close it. Injury, powerups, alternate position/camera
writers, changed loading phase and other flag-contact mechanisms are outside
this ordinary offset-construction comparison. No pilot is justified merely by
the presence of a long-looking Bill wait.

## Completed independent low-wrap bound

The independent source review is saved in [screen-edge-bound/README.md](../screen-edge-bound/README.md), with its offline `check.py` and `bounds.json`. Under its stated ordinary-motion scope, task4 is bounded at12862 for the high wrap,12842 for a loaded-star low wrap, and12846 for the generous second-switch alternative. Even granting an unloaded star and immediate low-wrap hit gives12830, two frames after the12828 gate. These are source bounds, not additional gameplay results. The measured E016 direct comparator above remains the actual no-Bill replay reference.
