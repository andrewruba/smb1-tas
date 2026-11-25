# Completing the real slot0 route

The [completed movie](candidates/slot0-completed.fm2) reaches correct8-3 readiness
at**13332**, **210 frames later** than R00013122. It uses the actual slot0
paratroopa setup, stomps the delayed rightward lower Bill, and performs the
Bullet Bill flagpole glitch including the castle-walk skip. Six fireworks explain
most of the extra ending delay. The parent independently confirmed13332 in
FCEUX. This is a working slower topology, not an improvement or promoted record.

This continuation used **4,988 explicit entries /4,586 distinct movies** in ten
finite batches, separately from the earlier9,502 short-screen entries. The
extended allocation was5,000;12 were unused. All batches use the unchanged
shared harness, branch12030, horizon13400 and the complete correct8-3 predicate.
Every batch has the real-slot0 no-op and an explicit R000 control; R000 readiness
is13122 in all ten. Read-only observers/probes are verification passes, not new
input trials. No RAM/ROM writes or emulator/harness edits occurred.

## The successive repairs

The original slot0 seed reached the desired allocation but its inherited tail
was broken. Each next failure was retained and repaired:

1. **Rebuild the paratroopa jump.** The slow route lands on the cannon floor12253
   and hits theX3170 wall12276 if it keeps running. A new jump gets over that wall
   and demotes the actual slot0 paratroopa. A retained early jump12258/hold32 and
   the later braking refinements reach the small landing at12342/Y192.
2. **Keep both tiny landing phases.** Post-stomp Left12297 or12298, neutral coast
   and a25-frame shifted brake reachX3261.625 or3261.6875 at12342. These states
   are preserved as `slot0-stair-base-12297.fm2` and `...12298.fm2`.
3. **Repair the first wall contact.** The inherited jump hit the side atY159 one
   frame before the floor check. Neutral12357 delays horizontal contact just
   enough: the second phase grounds12364/Y160, then12386/Y112. This is a narrow
   walljump between brick columns, not a broad platform landing.
4. **Repair the next wall contact.** LR12397 yields ground12408/Y80; the following
   hop reaches the column top12421/Y48. The retained `slot0-column-top.fm2`
   contains the complete climb. Its unrepaired final departure gets to the pole
   too early and is struck by the delayed Bill12525.
5. **Separate the Bill wait from the climb.** A neutral top wait stops safely at
   X3287.4375. Replaying the old walking/braking sequence from rest fails because
   its LR/Left pulses assume an existing speed. A fresh continuous-RB run restores
   the launch. Early variants stomp the Bill from its left, but their bounce ends
   before Mario reaches the pole; `slot0-bill-stomp.fm2` preserves that milestone.
6. **Align the final stomp from ahead.** Pause13 frames from12422, run32 RB frames,
   then anchor the original air tail to the new jump12467. Mario stomps the Bill
   at12521, X3437.125/Y173 while the Bill isX3427. Pole control switches directly
   to engine5 at12525, X3449.375/Y165. Mario returns toX3442/Y176 and stays there
   through the ending; the castle walk is skipped. No death occurs.

The canonical completed movie SHA-256 is
`9c742106b2cc283b8870dfc6af09e759819b25697f7a2ca4f8e20cbc7fd3590c`.
Its earlier provisional `slot0-completed-ordinary.fm2` name was incorrect and
has been removed; the bytes were unchanged when copied to the canonical name.
Historical independent replay commands may contain that old filename.

## Why the working route still costs210 frames

| Event | R000 | Completed slot0 route |
| --- | ---: | ---: |
| Accepted lower rightward Bill |12225|12275|
| Bill stomp |12471|12521|
| Pole engine5 / castle-walk skip |12475|12525|
| Game clock at pole |338|336|
| Fireworks counter selected |255 (none)|6|
| Correct8-3 ready |13122|13332|

Native timing and the parent's independent FCEUX timer checks agree. The
candidate selects six fireworks12526. They consume the counter at12895,12927,
12959,12991,13023 and13055; the next-level transition follows the usual interval
boundary. The50-frame later shot therefore does not translate directly into a
50-frame later8-3 start.

`GameTimerFireworks` in pinned `prg.asm:9601` selects fireworks for final timer
digits1,3 or6. In this route the gameplay clock reaches336 at12515. If ordinary
gameplay remains active, the next24-frame clock tick is12539; triggering pole
control on that frame can preempt the gameplay timer update, so a later entry
must actually be checked rather than assuming it sees335. The ending's rapid
points-countdown digits are not gameplay clock ticks.

## A real ascending Bill stomp, with a different finish

Source `ChkForPlayerInjury` (`prg.asm:10555`) permits enemies with ID≥7, including
cannon Bills, to be stomped while Mario rises when MarioY+12 is above the enemy.
That branch does not permit the same ordinary first-Goomba collision. The
Bullet-specific bounce sets vertical speed−3 (`EnemyStompedPts`).

An input-only test confirms the ascending case. From the pole-base wait, fresh
A12524/hold4 jumps fromY176 to172; at12525 Mario isY168 and rising when the Bill
is defeated. The extended bounce leaves MarioY164 on12540 with gameplay clock335.
Starting Right only then fails to get into the pole base before the bounce ends.
Starting Right12535 instead lands on top of the base atY160 and triggers
**ordinary flag control, engine4 at12543**. It waits for the flag, switches to
engine5 at12604 and walks to the castle aroundX3554. It avoids fireworks but
reaches8-3 at13353,21 frames later than the completed Bill-glitch route.

That distinct result is preserved as
[slot0-ascending-ordinary.fm2](candidates/slot0-ascending-ordinary.fm2), SHA-256
`aa9e3b3504468c340b1040f164f9515d2ef9e48c276a9989686a56d68206bb21`.
The parent independently confirmed this13353 result in FCEUX (trace SHA-256
`17ebce1313c86bdbc5492771655353c8cd874ee2a65a8c1e3dac3e2cbe6539dd`).
This finite family does not rule out another way to combine an ascending stomp,
clock335 and the pole-base clip.

## Finite bounds and reproduction

All rows include two controls. Run the named generator with a fresh `--out`,
then `scripts/try_inputs.py --movie experiments/E015-bill-route-rebuild/double-stomp/candidates/early-chain-paratroopa-slot0.fm2`,
that config, a fresh run directory and `--timeout 240`.

| Generator / local run suffix | Entries | Bounds set before that family |
| --- | ---: | --- |
| `slot0_continue.py` /`contact-001` |506|Jump12258–12275;holds8/12/16/20/24/28/32; inherited tail shift21/25/29/50 |
| `slot0_landing.py` /`landing-001` |386|Four successful contact tuples;tail shifts20–31;post-stomp Left absent/12296/12297/12298;RB or neutral coast |
| `slot0_stairs.py` /`stairs-001` |296|Two tiny landing phases;first hop hold4–10;next tail shifts24–30;original/R/RB steering |
| `slot0_wall.py` /`wall-001` |542|Two phases;hold5/6/7;N/L/LR pulse start12343–12357,length1/2,preserving A |
| `slot0_wall3.py` /`wall3-001` |686|Two repaired lower-wall prefixes;hold5/6/7;N/L/LR pulse start12387–12405,length1/2 |
| `slot0_wait.py` /`wait-001` |382|Top wait18–36;neutral or initialL2/L4/L6/LR1;old final jump hold1/3/5/7 |
| `slot0_depart.py` /`depart-001` |366|Top wait8–32 step2;fresh RB run16–28 step2;final Left brake0/2/4/6;anchored air tail |
| `slot0_bounce.py` /`bounce-001` |422|Top wait8–22;run30–36;Left brake0–3;anchored air tail |
| `slot0_ascending.py` /`ascending-001` |770|Stationary pole-base fresh jump12520–12525;hold1–8;start RB12530–12545 |
| `slot0_micro_entry.py` /`micro-001` |632|A12523/24/25 held4;early RB12524–12528,length1–3;one N/L frame;RB resumes12537–12543 |

Full local names start `double-slot0-`. Later generators depend on the retained
predecessor movies named in their source, so reproduce earlier families first.
Use `tail_observe.py` for `contact-001`, `micro_observe.py` for `micro-001`, and
`landing_observe.py` for the other families.
The latter adds dense grounded-state checkpoints for the walljump repairs.
`finish_probe.py` and its Lua worker add read-only timer/fireworks state to the
existing native full-start probe pattern; `tail_screens.lua` captures the
baseline column geometry and does not mutate the game.

`python3 experiments/E015-bill-route-rebuild/double-stomp/summarize_continuation.py`
validates all run/control/output hashes and regenerates
`continuation-run-summary.json`, `continuation-screening.csv`, selected event and
checkpoint tables, and `continuation-timing.csv`. Of the4988 entries,538
noncontrol movies reach8-3 by13400: nine from the final launch refinement,247
from the ascending family and282 from the micro-entry family. Each is scored by readiness, not by Bill timing alone.
Full traces, screenshots and exhaustive trial movies remain ignored locally.


## Final focused micro-entry check

The final632-entry family tested the previously unscreened early horizontal window:
fresh A12523/12524/12525 held4; RB pulse12524–12528,length1–3; one following
neutral or Left frame; then neutral until RB resumes12537–12543. Every horizontal
edit preserves the A pulse. The Cartesian product has630 variants plus two
controls, bringing the continuation total to4988 within its5000-entry allocation.
The existing column-top/pole-wait movie supplies the prefix. Branch12030,
horizon13400, correct8-3 predicate, harness and observers remain unchanged.

Hypothesis: a small early horizontal entry while Mario remains low, followed by
braking and delayed release, may preserve pole-base clipping until the gameplay
clock is335. This is a testable setup, not an asserted working clip. The read-only observer classifies actual pole controls, gameplay clock and castle
walk separately; no new Bill-glitch finish was found.


The632-entry micro family also passes both restored controls. Excluding its two
controls,336 variants never reach pole control,282 enter ordinary flag control
with clock335/no fireworks, and12 enter ordinary flag control with clock336/six
fireworks. No variant switches directly to pole engine5. All282 clock335 cases
reach8-3:273 at13353 and9 at13374. None improves the retained13332 Bill-glitch
finish. `micro-pole-outcomes.csv` retains the per-trial classification and actual
clock/flag/castle-walk observations. This bounds the early pulse/hold/release
family; it is not a proof that every possible micro-entry is unavailable.
