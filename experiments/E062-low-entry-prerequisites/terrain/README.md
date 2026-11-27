# E062 terrain audit: lower entries in 1-1, 4-1 and 8-1

This offline audit finds no demonstrated replacement for E060's costly enemy
bounce into the lower floor. The promising-looking 4-1 gap lacks the ceiling
used by the donor's short jumps. The first broken step in 8-1 has that ceiling,
but the original approach does not supply a low contact. **Zero new emulator
runs, input histories or policy grids.** These are prerequisites for a later
defined experiment, not negative gameplay results for every possible route.

`evidence.json` pins the existing E025 original-start FCEUX trace, loaded
columns, validation, R000 movie and verified disassembly. It also pins E060's
unchanged R000 replay to cross-check frame5132 and recover its extra physics
bytes. Samples are after the numbered input update; world/level bytes in the
JSON are zero-based. Loaded columns record actual block-buffer contents, not
terrain inferred from screenshots. Each13-byte vector starts atY32 and advances
by16px. Nonzero tiles are retained exactly; a nonzero coin is not asserted to
be a solid ceiling.

## Recorded departure states

| R000 sample | Position | State and velocity | Original continuation |
| --- | --- | --- | --- |
|4-1 after5131|X2873.0625,Y176|Grounded, rawX40, vy0|One more grounded update|
|4-1 after5132|X2875.5625,Y176|Grounded, rawX40, vy0, moving/facing1|Fresh A on5133; actualY171|
|8-1 after10217|X5705.9375,Y144|Grounded on the second pipe, rawX40, vy0|Neutral10218 givesX5708.375/raw39|
|8-1 after10219|X5710.8125,Y139|Original jump, rawX39, vy−5|Lands on first step at10241,X5764.4375,Y144|

Frame5132 has cached speed40, main/fall force144, vertical fraction40,
vertical move force0 and running timer10 in E060's full-RAM replay. Its
position, speed and state agree with E025. E025 does not record MovingDir or
the retained fall-force byte at10217; this audit does not invent them.

Removing5133's or10219's A press would create a new history. Earlier informal
no-jump projections are source reasoning only; they are **not** rows in these
traces, verified Y192 support, or candidates that have passed a continuation.

## 4-1: a lower floor contact alone is insufficient

| WorldX span | Loaded terrain |
| --- | --- |
|2784–2831|48px pit|
|2832–2879|Floor atY208/224|
|2880–2911|32px pit|
|2912–3023|Floor atY208/224; no solidY192 ceiling|
|3024–3039|Isolated solid column atY160/176/192, floor208/224|
|3040–3071|32px pit to the column's right|
|3072–3327|Floor208/224|
|3328–3471|Final staircase, beginning atY192 and rising toY80|

At the right edge2912, a small Mario's right side first overlaps atX2899,
right foot at2900 and head at2904. The original grounded5132 state precedes
the gap; omitting the next jump could change the descent and contact phase.
No such altered descent was played in this audit.

Even granting a hypothetical groundedY192 contact, the donor's immediate
repeatable jump is missing its ceiling. A low-cache fresh jump first moves
Y192→188; the small head probe is thenY206, sampling row192. That row is empty
through2912–3023. The head therefore does not receive the donor's immediate
vy1 reversal there. Merely preserving a tiny negative speed would move left,
while the forward side obstruction can eject and zero positive speed. A
transient foot-supported state is not yet a route through the floor.

The isolated column3024 supplies the missing ceiling, but its adjacent pit is
on the right. Its left approach is continuous floor. Entering it from below
therefore needs a different, likely reversed approach; frame5132's rightward
drop does not provide it. The final staircase also has ordinary floor on its
left. This is a geometry distinction, not proof that all reverse entries or
other vertical reversals are impossible.

## 8-1: a real ceiling, with the contact still missing

| WorldX span | Loaded terrain |
| --- | --- |
|5504–5535|First pipe, topY160|
|5536–5679|Floor208/224|
|5680–5711|Second pipe, topY176, body192|
|5712–5743|Floor208/224; no overhead solid|
|5744–5759|16px pit|
|5760–5775|First step, solid176/192 plus floor208/224|
|5776–5791|16px pit|
|5792–5807|Second step, solid144–192 plus floor208/224|
|5808–5823|16px pit|
|5824–5839|Third step, solid112–192 plus floor208/224|
|5840–5855|16px pit|
|5856–5887|Top step, solid80–192 plus floor208/224|
|5888–6015|Floor208/224 before the flag|

The first step has the row192 ceiling that 4-1's ordinary floor lacks. Its
right-side, right-foot and head thresholds areX5747,5748 and5752. The last
left-foot support on the preceding floor disappears atX5741, leaving only7px
of horizontal travel before the right foot reaches the step. A simple fast
no-jump departure is not automatically a lower entry: it can encounter the
step while still near ordinary floorY176. Leaving the pipe starts32px higher
than that floor. The actual baseline instead jumps and lands atY144.

A useful new setup must demonstrate a sufficiently low first contact,
preserve right-foot overlap at5748, and reach head overlap5752 while the
lower-row head bonk remains usable. GroundedY176 or an ejected low contact
does not establish this. After movement, `PlayerCtrlRoutine` rewrites
MovingDir from nonzero horizontal speed immediately before background
collision (`prg.asm:4399–4408`). Positive raw speed with MovingDir2 cannot be
chosen as an independent ordinary contact state. Zero speed can preserve
MovingDir2, allowing the invalid-foot +1 correction, but the approach must
actually create that state.

No recorded low enemy bounce is available here. E025's final mobile Koopa is
still atX5469,Y184 on10196 and is inactive on10197. Slots0–4 are empty at10217
and10241. The final mobile enemy stream ends after the upstream Koopa group
(`levels/enemies.asm:158–166`). Ordinary walkers/shells reflect from pipe
bodies; kicking does not launch them vertically. The earlier
[E049 audit](../../E049-enemy-assisted-endings/prerequisite-review/README.md)
documents the two pipe barriers and missing bump-block transport. These facts
do not exclude a separately established unusual enemy initialization.

A controlled bonk on the second pipe is also an unproved extra setup. From
its right, the left side first overlaps the pipe atX5709, while the head
requiresX≤5703. The head is6px farther inside than the first side contact.
There is no overhead block along5712–5743 to reverse a normal forward jump.
Simply proposing a pipe bonk does not supply the missing low trajectory.

## 1-1 and the next decision

The retained post-warp terrain2560–3167 has no pit before the final staircase:
it contains ordinary floor, pipes2608–2639 and2864–2895, and stairs beginning
2896. E060's demonstrated entry near2480 is upstream of this window. The map
alone supplies no cheap local replacement for that donor setup.

The decisive source is the small probe table (`prg.asm:12295–12359`), head
reversal and foot landing (`11145–11233`), signed-speed ejection
(`11547–11589`), and fresh-jump force selection (`4858–4871`, `4910–4987`).
Grounding requires nonnegative vertical speed and Y low nibble below5;
player background collision exits atY≥207. These facts constrain a new
contact proposal but do not prove controller reachability.

No ≤64-policy pilot is justified by this audit alone. A later definition
should first name the departure or vertical reversal that changes the
measured contact condition, and retain lower support, head overlap and a
surviving continuation as distinct gates. No time saving or record promotion
is claimed.

Reproduce the retained observations without launching an emulator or writing:

```sh
python3 experiments/E062-low-entry-prerequisites/terrain/check.py
```
