# Appendix: why the full Bill ending requires rising contact

Final source-only clarification to `cannon-dependency.md`; the earlier files are
unchanged. No emulator, input history, RAM change or new search. This appendix
narrows the26-update bound explicitly to the **ordinary single-Bill-bounce full
flagpole shortcut that skips both descent and the castle walk**. It is not a
bound on every possible later descending flag contact.

## Decisive contact order

The saved8-2 column216/X3456 has ball24 atY32, shaft25 throughY176, base61 atY192,
and floor54 atY208/224. Its E025 row was rendered on12270. Ordinary left-side
attachment accepts playerX3446..3449; the right-side band is3462..3465. These
are player-X nibble6..9 checks in `HandleClimbing` (`prg.asm:11371–11384`).
In either band, at least one foot overlaps the solid base column.

For the immediate full-shortcut heightY165..167, feet atY+32 sample197..199,
inside base61. The lower-side probe atY+24 samples189..191, still shaft25.
The ordering is exact:

1. `DoFootCheck` reads both feet (`11180–11197`). Base61 is neither climbable
   nor invisible.
2. `ChkFootMTile` loads vertical speed and executes **`BMI DoPlayerSideCheck`**
   (`11202–11206`). Negative speed allows the subsequent shaft attachment.
3. With zero or positive speed, low Y nibble5..7 fails the `<5` landing test.
   The routine **tail-jumps to `ImpedePlayerMove`** (`11215–11220`), whose RTS
   returns from background collision (`11547–11584`). It never reaches
   `HandleClimbing` on that update.

Therefore a descending or zero-vy arrival cannot attach in this same useful
band. A later input might create a new rising contact, but that would need a
new jump/support/bounce and lies outside the one uninterrupted Bill-bounce bound.
The same argument applies to standing big Mario and crouching big Mario: feet
remain+32 and the lower sides+24 (`12295–12308`). The standing upper-side shaft
probe does not create an alternative attachment; `SideCheckLoop` skips
climbable upper tiles before checking the lower half (`11243–11267`).

For context, Y162..164 can skip the slide but its next foot check lands atY160,
leaving the ordinary climbing-switch/castle-walk delay. AtY168 or lower the
ordinary lower-side probe is already in the base rather than shaft. The pinned
E043 low-contact audit documents those different outcomes. It is incorrect to
replace the full-shortcut rising-band condition with the weaker statement
“Mario eventually touched the pole.” A camera wrap, absent pole object, another
position writer, or separately restored ending state is a different mechanism.

`FlagpoleRoutine` permits immediate engine5 atY>=162 (`5466–5506`). Once an
ordinary rising165..167 grab has set climbing, the next invalid-foot correction
can clear collision bit0 and start the countdown via `PlayerEndLevel`
(`4654–4675`). The full-shortcut implication depends on the appropriate moving
direction; the lower bound generously grants that favorable state rather than
proving it reachable for the powered candidate.

## Stronger joint travel bound

Retain the earlier optimistic grants: powered cleanup11710 atX1609.875,
instant running speed40, no terrain loss, perfect cannon timing, first accepted
rightward flight as early as12305. Grant a single Bill bounce with vy−3,
minimum land gravity30 and zero initial fraction. It has at most26 rising
updates, so the horizontal distance d from bounce to pre-attachmentX3446 is
at most65px at2.5px/update. Extra waits or backward motion cannot improve this
time bound.

Let n be active Bill movement updates through the bounce and m be Mario updates
after that bounce through attachment. Grant the largest possible initial Bill
fraction255/256 and the wider big-Mario box. Since Mario's left edge isX+2 and
the Bill's right edgeX+13:

```
n >= ceil((3446 - d - 11 - 3056 - 255/256) / 1.5)
m >= ceil(d / 2.5)
0 <= d <= 65
```

For any real d in that interval, their sum is at least

```
n + m >= ceil(378.00390625 / 1.5 - 65 * (1/1.5 - 1/2.5))
      = ceil(234.669270833...)
      = 235 updates.
```

The endpoint d65 grants209 Bill updates plus26 Mario updates and attains that
integer lower bound. Counting the first accepted-flight frame as movement
update1 gives **earliest attachment12305+235−1=12539**. This is stronger than the
earlier deliberately weakened stomp-only12513 bound. It also avoids crediting
the65px of post-bounce travel as instantaneous. Actual geometry, alignment,
growth recovery, cannon allocation and acceleration only add costs within this
ordinary mechanism.

The earlier26-update claim is therefore valid for its intended full no-walk
ending, with the contact restriction made explicit here. No52-frame descending
airtime bound is needed or asserted. An ordinary descending grab remains a
different, slower ending path; an independently demonstrated alternative
powered ending would require a separate audit rather than this bound.

## Provenance

`cannon-contact-appendix-pins.json` pins the exact source, E025 columns, E043
low-contact audit and frozen predecessor note. The arithmetic is source-derived,
not replayed. The earlier data and conclusions remain available verbatim.
