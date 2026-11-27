# Transition overlaps and shared state — prerequisite audit

This is source/evidence research only: **zero new input histories and zero emulator runs**. `facts.json` pins the verified source and existing evidence; `selected-states.csv` retains thirteen unchanged R000 states from E025. This audit does not reopen the parked late 4-2 roof arm or any external donor retrieval.

## Distinct source lead: hazard interruption during a transition

The ordinary collision dispatcher requires engine 8 before testing player/enemy contact (`prg.asm:10468–10504`). Power-ups use that same dispatcher. The player background collision runs earlier, so a flag or pipe that has already selected a transition normally prevents a same-frame ordinary enemy/power-up from replacing it.

**Hammers and firebars are exceptions.** `PlayerHammerCollision` (10375–10414) and `FirebarCollision` (8877–8956) test timing, geometry and invincibility but do not require engine 8. Both can reach `InjurePlayer`; powered injury writes engine 10 and TimerControl=255, while a small-Mario hit selects death engine 11 (10583–10620). `GameCoreRoutine` runs the player routine, then enemy and misc-object processing while the major task remains gameplay (4080–4117). This supports a possible interruption of pipe/flag/entrance engines, not a demonstrated shortcut.

Axe handling is different: `HandleAxeMetatile` changes major mode/task (11344–11352), and the GameCore task check returns before later hazards. Ordinary same-frame axe-then-hammer cancellation is therefore not supplied by this ordering.

### Conditional quantization effect, not a reachable candidate

NMI decrements TimerControl instead of frame/interval timers while it remains nonzero (117–141), but `RunStarFlagObj`/`AwardGameTimerPoints` have no TimerControl gate (9587–9651). A powered hazard hit while StarTask2 is already converting the clock could therefore freeze IntervalTimerControl while clock conversion continues. The injury routine clears TimerControl at200 after starting at255 (4562–4597): conditionally 55 frozen timer updates, or13 modulo21, if engine10 remains active until that cleanup. An intervening flag/pipe writer could prevent that cleanup; its longer timer lifetime would need its own model. This is a concrete source distinction from pausing the whole gameplay loop. Enemy dispatch itself does not add a global TimerControl gate (6726–6748,8037–8091).

There are two missing prerequisites. First, a controller-reachable hazard must remain close enough to the active ending. Second, `DonePlayerTask` returns to **engine8**, while `PlayerEndLevel` **engine5** is the code that recognizes StarTask5 and calls NextArea (4654–4699). The ending cannot simply be assumed to resume automatically. Reattaching the pole may restore its flag engine (11375–11425), but no affordable path is demonstrated. Acquiring a mushroom adds growth/setup cost; no current powered original-start route pays that cost through this effect alone. Even the conditional phase shift is not proof of an earlier complete section.

## Actual nearby hazards and geometry

The following are observations from the pinned E025 original-start trace; altered spawning, movement or preservation is not established here.

| Location | Measured setup | Missing overlap |
| --- | --- | --- |
| Late8-3 | At14300 MarioX2942.9375/Y148, last live HammerBro slot2 X2975/Y184; by14320 it is defeated atX2973/Y195. Pole isX3424. | No ending-near hammer. The ordinary bro shimmies at raw±4 and can walk left at−8 (`MoveHammerBroXDir`,8316–8337); this does not provide a rightward carrier to the pole. |
| Second8-4 entrance |15821–15917: MarioX1848/Y240→144, engine7→8; initially only plants1848/1960/2120.| Normal plant/enemy collisions cannot interrupt engine7 because of the engine8 guard. |
| Third8-4 entrance |16258–16354: X3128/Y240→144, initially plants3128/3272/3400.| Same guard; no nearby hammer/firebar observed. |
| Water entrance |16623–16719: X56/Y240→144; plant56.| Same guard; E033 also records no whirlpool entries on the baseline water route. |
| Water exit |17467: X1088.125/Y112/engine2; firebars ID27atX900 and ID29atX1028.| ID29 is a short firebar, at most40px radial displacement. It does not supply an ordinary pipe-contact overlap at playerX1075+; exact firebar collision uses rendered sprite X and would need confirmation for any abnormal rendering proposal. |
| Final8-4 emergence |17493–17589: X4152/Y240→144; HammerBro appears farther right, X4374/Y139 at17540 andX4362/Y184 at17589.| No demonstrated hammer interception at the emergence. The next usable pipeX4256–4287 is closer to the bro, but interrupting it has no identified earlier required destination or finish benefit. |

The bro/hammer statements are local geometry observations, not a global proof against every preservation route. Hammer projectiles use raw±16 horizontal speed (`HammerXSpdData`,5781); no transported ending hazard has been measured. A death-only interruption would not be a useful TAS pilot. In particular, `PlayerBGCollision` explicitly rejects engine11 (11100–11107), so small-Mario death does not simply allow reattaching the flag during the death arc.

## Other overlaps checked against existing coverage

- **Pipe destination changes during entry:** already explicitly considered in E033's entrance-prerequisites. Destination parsing can continue during the48-frame descent, but the required earlier mouths are behind the necessary camera boundary. E039 already explores the actual third-room destination/turn-back coupling. This is not a new candidate.
- **Timer carry after interruption:** vertical entry always writes48 (11497–11514). Side entry conditionally retains an old timer only at zero X nibble (11299–11324); its ordinary entry then decrements the timer itself (4517–4527). Injury cannot make this timer count down while the pipe routine is suspended. No close vertical-to-side-pipe pair with the required hazard and useful destination was identified.
- **Spring/vine carry:** local position writers exist, but ordinary initialization clears the low-memory spring/movement state and timer block (2135–2145,2254–2273). Existing E033/E031 cover spring scroll behavior; the known vine route is already explored. No new adjacent pipe/flag interaction was found.
- **A tied next-section start with another FrameCounter phase:** E048 demonstrates a warp-entry phase difference, but the first stomp reconverges without a gain. Its normal-flag phase audit separately explains why an ordinary timer-expiry-tied ending fixes the initialization frame. Merely selecting another earlier contact within that bucket does not bypass quantization.

## Decision and decisive reopening gate

No new input pilot is justified by this audit alone. The least-covered concrete prerequisite is **a powered hammer/firebar hit during an already-active transition, followed by recovery into the required next transition without adding more time than it removes**. A future original-start setup must identify actual hazard coordinates/phase, retained mode/timer fields and a route back to engine5 (for ending conversion), or an earlier correct room (for pipe interruption). Only then would a small fixed overlap/no-overlap comparison have a meaningful gate. A larger input grid or a mere engine interruption would not answer that question.
