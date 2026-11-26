# E017 follow-up — 8-1 force lead and ending prerequisite

Read-only audit, 2026-11-26. **Zero new controller histories or emulator runs.**
Measurements below come from the retained R000 E025 trace; proposed force changes
and bounds are source calculations, not newly observed trajectories. This is a
scoped assessment of the ordinary left-side flag-base approach, not a global
impossibility claim or a repeat of the separate screen-edge ending investigation.

## Retained force opportunity and actual ending

At frame10216 R000 is X5703.4375/Y144, grounded, raw speed40 and force248.
Neutral10217 changes force to40 without reducing speed; neutral10218 then reduces
speed to39. Source arithmetic predicts that Right10217 instead leaves force220
at the same X; neutral10218 would retain40. The previously identified later
1.75px lead and final-jump repair10278→10277 remain **untested predictions**.
Earlier landing/contact timing could change the inherited suffix, so the lead
must not be treated as a completed flag or section saving.

The unchanged trace records:

| Event | Frame | Relevant state |
| --- | ---: | --- |
| First base impedance |10338|X6005.4375/Y167, raw0, force224, collision254|
| Interior ground |10341|X6006.5/Y176, raw0, force156|
| Fresh jump |10342|X6006.4375/Y172, raw−1|
| Following rise |10343|X6006.375/Y168, raw−1|
| Pole grab, engine5 already selected |10344|X6009.4375/Y164, clock200|
| Settled on base |10345|Y160, climbing|
| First / second climbing switches |10368 /10392|X6023.4375 /6027.4375|
| Castle countdown, StarFlagTask2 |10470|X6115.25/Y176, clock200|
| StarFlagTask3 |10671|Clock000|
| Six-interval timer set, task4 |10703|IntervalTimerControl3|
| Task5 / next-level task0 |10812 /10813|Normal ending transition|
| Correct playable8-2 |10979|World7, level1, engine8|

The baseline already bypasses flag descent. Its remaining ending includes two
24-frame climbing waits, acceleration/walking to the castle, timer conversion,
and the interval/loading sequence. `PlayerEndLevel` forces Right, so controller
input after attachment does not independently retime those climbing waits.
`PutPlayerOnVine` resets actual horizontal speed and force and fixes integer X;
the small inherited X fraction is not an18-frame ending improvement.

For the same no-fireworks ending/loading path, setting the six-interval timer
by10685 lets the10686 interval tick decrement it; setting it on10686 misses that
tick because NMI timer updates precede gameplay. Relative to10703, this is an
18-frame prerequisite, conditional on the other ending/loading gates. An ordinary
grab18 frames earlier would also freeze clock201 instead of200: the actual clock
changes201→200 on10333, and a last digit1 requests one firework. Thus an earlier
flag frame alone cannot be scored by simply subtracting18.

## Distinct useful contact, and the ordinary-ground constraint

A first **rising** shaft grab atY165–167 is a materially different prerequisite:
on the following ending update the base foot check can impede rightward movement
instead of settling atY160, allowing the ending collision-bit gate to start the
castle task at the base. This would have enough potential to justify a test if
a controller-reachable setup were identified. It was not reached here.

Actual loaded terrain has the pole atX6016–6031, shaft throughY176, a solid base
atY192, and floor atY208. Small Mario's side probes use X+2/X+13 and Y+24;
`HandleClimbing` accepts player-X low nibble6–9. From the left, the required
shaft alignment is therefore integer X6006–6009.

The measured low-cache jump gives176→172→168→164. Cached speed≥25 would instead
initialize speed−5, giving176→171→166. However, the ordinary first-ground-contact
route cannot retain that cache at a sufficiently advanced X:

1. Before a collision-free descending landing nearY176, the preceding frame's
   Y+24 already samples the base row. Avoiding its right-side collision requires
   X<6003. With ordinary cap40, the next pre-collision X is<6005.5.
2. The grounding frame's right-side correction leaves X<6004.5 and actual speed0,
   even if the pre-collision cached speed remains high enough for the fast jump.
3. Granting the maximum two raw speed units of acceleration per update, and
   even ignoring further impedance, the next two updates add at most0.375px.
   TheY166 sample remains X<6004.875, short of6006. The positive-motionY171
   branch normally incurs another−1px correction and is worse. Choosing a
   negative first update to avoid that correction cannot exceed this generous
   no-impedance bound.

Repeated low-speed corrections can advance Mario farther inside, as the actual
baseline demonstrates, but normal horizontal updates then reduce the cached
speed below25. This closes the simple first-ground-contact coupling to the small
force lead; it does not exclude a different earlier support or enemy-assisted
state. The retained final corridor supplies no ordinary enemy assist: frame10276
has only flag object48; frames10300,10320,10338 and10344 have only flag48 and
castle-star49. No finite new input family was justified by this audit.

## Source and retained evidence

All paths are repository-relative. Local CSVs are retained, ignored evidence.
Relevant `prg.asm` anchors:123–139 (NMI timer ordering),4654–4675 (automatic ending
and collision-bit gate),4715–4720 and4798–4853 (climbing timer/switch),4858–4870
and4931–4973 (jump speed/cache),4991–5138 (friction/cache),5466–5507 (immediate
engine5 threshold),9601–9618 and9695–9711 (fireworks and ending timer),
11180–11240 (feet),11373–11456 (shaft alignment/attachment),11547–11587
(impedance),12296–12308 (probe adders).

| Evidence | SHA256 |
| --- | --- |
|`movies/reference/happylee-smb-warps-1715M.fm2`|`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`|
|`external/smb1-disassembly/src/prg.asm`|`01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137`|
|`local/experiments/E025/fresh-r000-001/trace.csv`|`558082d7de5a2e64159893bd3df96615c9a5f66593e85c964a45489f894a919c`|
|`local/experiments/E025/fresh-r000-001/columns.csv`|`4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477`|

Trace rows10216–10246 establish the force window;10276–10346 the final jump/contact;
10368,10392,10470,10671,10685–10686,10703,10812–10813 and10979 the ending gates.
Visit11 column376 (worldX6016), first recorded10246, contains the pole/base;
column383 (X6128), first recorded10289, contains the castle-door blocking tile.
