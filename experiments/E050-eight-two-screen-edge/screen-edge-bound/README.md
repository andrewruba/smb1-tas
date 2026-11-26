# E050 — 8-2 screen-edge ending source bound

**Close the ordinary screen-edge transfer without a trial.** Its high-grab form
misses the earlier 8-3 boundary by at least34 frames. A low grab can exploit the
broken stairs differently from4-1, but the best overly generous immediate-hit
bound still misses by2 frames, and that camera position has not loaded the castle
star. This is a conditional source calculation, not emulator coverage or a
game-wide impossibility claim. No new controller history or emulator run was made.

## Measured comparison and scoring

R000 starts8-2 at10979/X40/raw0. Its Bill bounce occurs12471; Y165 flag contact
12475 leads to StarFlagTask2 at12476, clock338. Task3/4/5 occur12815/12847/12955,
and correct8-3 control is13122. The prior interval tick is12829: task4 must be set
by12828,19 earlier than baseline. NMI decrements timers before gameplay, so setting
the timer on12829 misses that tick. With the same subsequent path, that earlier
boundary would yield13101. These are saved E025 states, independently matched
against E013 by the [timeline inventory](../timeline-review/README.md).

The Bill wait is avoidable for an ordinary ending: E016's retained and FCEUX-checked
direct control reaches the pole12374/clock342 with no fireworks, but8-3 is13185,
63 slower. Its pole is101 earlier than R000; the ending is not the same. The
earliest tested ordinary pole12362 causes three fireworks and gives13248. See
`experiments/E016-bill-synchronization/pace-control/README.md` and its pinned
`run-summary.json`. The113.05-frame raw40-equivalent slowdown in the inventory is
a progress comparison, not an extra amount that can be added to this measured101.

## Offset and startup lower bounds

Reuse the independently reviewed E043 offset argument, with normal timer updates,
small Mario, ordinary raw speed within±40, arbitrary LR masks/facing/support and
ideal terrain. Exclude injury/powerups, pause, altered initialization, transport,
vine switches, earlier scroll lock or another position/camera writer. Ordinary
vertical enemy bounces and the8-2 spring are allowed as described below.

An actual background ejection resets speed0/timer16. Its next15 updates can
suppress scrolling. Grant acceleration2 raw units/update, greater than the real
maximum456/256. A k-update block, k≤15, advances at most k(k+1)/16≤k real pixels.
A +1 ejection requires nonpositive speed and replaces, rather than supplements,
positive movement. Partition repeated resets into disjoint blocks; n charged
frames advance at most n pixels and cost at least1.5n pixels versus raw40.
Fractional carries do not exceed the integer k bound. Grant free normal integer
separation113. This grants ideal contacts and recovery, not reachable histories.

The pole is3456. Ordinary first attachment requires pre-grab integerX≥3446,
sets integerX3449, then the first Right climbing switch adds14 to3463. Wrapping
requires camera≤3207 and pre-grab separation≥239: at least126 extra separation
pixels, hence189 lost world pixels. Independently, the first20 updates fromraw0
travel at most26.25px, losing23.75px. They end atX66.25, before any above-floor
contact (first staircase272); this charge is disjoint from offset construction.

Thus first-switch contact cannot precede
`10979 + ceil((3446−40 +23.75 +189)/2.5) =12427`.
The contact clock is340. The pre-grab running clock is exactly
`400−floor((C−1−10979)/24)`; C+clock(C) never decreases, so later attachment cannot
improve the bound by merely reducing the clock. Grant no fireworks or music delay.
Task2→task4 then costs clock+1+32 updates.

## Exact low-grab collision order

An ordinary rising first grab atY162–164 enters engine5 on C. On C+1 climbing
physics sets vertical speed0; its base foot check rounds toY160. The side check
reattaches to the shaft. The nonclimbing grab update set ClimbSideTimer24, and
engine5 supplies Right immediately; there is no zero-horizontal engine4 update
to clear that timer. NMI first decrements it on C+1. The first possible +14 switch
is therefore **C+24**, not C+23 or C+1. This ordering matches E043's recorded
ordinary low grab. Incoming moving direction survives, but cannot change this
nibble0 landing into an invalid-foot collision.

At wrapped camera3200–3207, small-Mario feet(+3/+12,+32) read stair `$61` atrow192.
The head(+8,+18) is not rising and supplies no correction. The feet land atY160;
the first side probe(+2,+24) hits solidrow176. Counter2 clears collision bit1
(mask253), adding1 only at raw0; it leaves the ending's bit0 set. Incoming moving1
versus2 does not change which side probe wins. `PlayerEndLevel` cannot advance
StarFlagTask on this update.

After that correction, worldX is strictly below3209. Right is forced without B;
the24-frame wait expired RunningTimer. The grounded walking cap is24, regardless
of retained cached speed/RunningSpeed. Continuous foot support throughX3228
ensures cached speed has fallen to this cap before the gap. A +1 zero-speed side
push also advances less than the granted1.5px/update. Before the first right-side
contact atpre-X3235 (probeX3248), no solid foot or side can clear bit0: column3232
is empty. Even granting instantaneous walking speed, at least18 further updates
are needed. The most favorable loaded first-switch low ending is thus C+42.

There is a faster *geometric* right-side hit atcamera3187–3197: left probe is in
emptyrow176 ofcolumn3184, right probe is insidecolumn3200. The feet still land;
counter1 then clears bit0 regardless of incoming moving1/2. But the castle star
has not loaded. Initial parser state is column24; each32 camera pixels starts
the next two columns, so starcolumn222 requires camera≥3200. Actual first spawn
is12415/camera3201, following camera3199 with no star. Ordinary scrolling cannot
preload it and move the camera back. Even **granting the missing star for free**,
camera≤3197 requires136 charged pixels/204px loss and contact≥12433; C+24 gives
task4≥12830, two late. Smaller cameras cannot improve that lower bound.

For completeness, grant a low second switch after another24 updates, +4 farther,
camera≤3211 and an instantaneous useful collision there. It requires122 charged
pixels and contact≥12425, but task4≥12846. A normal second switch moves outside
the shaft's thin nibble6–9 acceptance and the background routine defaults it to
falling/ground unless the wrap intervenes; no continuing free sequence of +4
climbing switches is supplied by the ordinary pole. This does not assess a
different reattachment/position-writing mechanism.

| Granted route | Earliest contact | Minimum C→task2 | Task4 bound | Late for12828 |
|---|---:|---:|---:|---:|
| High first switch, instant wrapped ending |12427|62|12862|34|
| Low first switch, loaded star, instant walking cap |12427|42|12842|14|
| Low immediate side hit, missing star granted free |12433|24|12830|2|
| Low second switch, instant ending granted |12425|48|12846|18|

The ordinary Y165–167 full-FPG condition itself remains outside this screen-edge
transfer bound. Finding a new way to reach it, another transition writer, changed
initial phase or powered/injury physics is a different prerequisite, not a reason
to widen the ordinary offset-recovery family.

## Springboard applicability

The real8-2 spring isX704, well after the disjoint startup charge. Its handler
moves playerY/vy and changes the phase; it does not write playerX or camera.
`MovePlayerHorizontally` returns early with phase1–4 in A, and its callers store
that as Player_X_Scroll despite frozen worldX. Any resulting camera motion is
positive, reducing the required separation rather than building it. During a
side-timer block, zero horizontal motion remains within the acceleration envelope.
The ordinary relative-X render refresh still runs; scroll stops below relative80
and cannot push the camera through Mario to create a favorable clamp.

E031 already measured12 frozen-X updates with18px forward camera motion and
independently checked all2048 RAM bytes on176 frames. This is retained evidence,
not a new test. Spring freezing cannot add cheap positive separation under the
stated normal-timer conditions. Injury/TimerControl remains outside the scope.

## Provenance and reproduction

`python3 experiments/E050-eight-two-screen-edge/screen-edge-bound/check.py` checks the saved JSON,
source/listing/trace pins,1,496 running-clock samples,1,976 interval transitions,
castle spawn pair, local tiles and exact rational arithmetic. `--write` regenerates
only the compact JSON. It runs no emulator and enumerates no controller
inputs. The proof's source assumptions are documented here, not established by
the arithmetic script alone. Pins are in `bounds.json`; source SHA256 is
`01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137`.

Source anchors (`external/smb1-disassembly/src/prg.asm`): NMI117–141;
parser2538–2584 and4143–4161; CastleObject3277–3332; order4099–4102 and4357–4420;
ScrollHandler4165–4243; PlayerEndLevel4654–4675; climb timer4716–4722,
climbing4804–4854; physics4886–4908 and4991–5049; flag5466–5507;
spring5519–5568/6487–6491/6540–6548; countdown9587–9704;
background reset11100–11126, feet11180–11240, sides11244–11335;
climbing11373–11456; impedance11547–11589; probe adders12295–12308;
render13757–13816/13892–13897. See also E043's reviewed offset-cost-bound.md
and E031's SOURCE_AUDIT.md. Compact source findings are committed; original traces remain local and ignored.
