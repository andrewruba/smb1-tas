# Actual loaded geometry and the two rebounds

The unchanged k6-h12 job completed with **zero new input trials**. All246840
previously observed values, four complete terminal RAM pairs and the branch
snapshot match. The extra output contains296 full snapshots; all74 baseline/noop
pairs and the repeated-baseline snapshot sequence match. The17 definition pins
were saved before this observation. Full snapshots remain ignored locally;
`analyze.py` checks and produces the compact evidence here.

The best `rba1` trajectory stomps two **Goombas**. On6867, enemy slot0 atX665/Y120
changes state0→4 and collision0→1, the stomp chain0→1, and Mario's vertical speed
+4→−4 without A. On6883 slot2 atX705/Y120 makes the same transition and the chain
becomes2. Slot1 remains alive between them. These state changes match the
`HandleStompedShellE`/`SBnce` branches, rather than merely resembling a bounce.

The original A6848–6850 hop also hits the ceiling on6857: playerX641.8125/Y77,
head sample(649,95), brick82→35 and block-bounce timer16. A6875 is airborne and
does not start a jump. After the two enemy bounces, Mario first lands6900 at
X749.3125/Y112. He remains grounded through6906/X764.3125, then falls6907.

Small Mario uses the following collision probes:

| Probe | Horizontal offset | Vertical offset |
| --- | ---: | ---: |
| Head | +8 | +18 |
| Feet | +3, +12 | +32 |
| Sides, both heights | +2, +13 | +24 |

`BlockBufferAdderData[2]` selects offset14. Earlier notes using headY+2 or an
upper sideY+8 used the wrong player-size row. With the actual platform topY144,
side clearance still requiresY<=119. The apparent difference between cached
ceilings was also this coordinate error; the loaded maps agree. Historical
input definitions and actual hook evidence remain intact, and explicit correction
notes were appended to the earlier arm READMEs.

The loaded floor atY144 continues throughX767. X768–799 is a32px gap, followed
by solid tileC0 atX800–831/Y144. Ceiling blocks atY80 continue throughX767.
The snapshots verify these actual buffered columns; extraction excludes columns
beyond the parser. The left foot loses support at integerX765, the right side
first reaches the far wall atX787, and the right foot reaches it atX788.
The actual6916 contact is too low (Y132), resets speed and sets side timer16.
A possible descending foot contact instead needsY117–119 there.

The earlier hop is relevant because three live Goombas occupy the otherwise
continuous floor. An unconditional omission is not justified. A narrow retiming
may pass above the first enemy and stomp the middle one, avoiding the final
bounce and landing early enough for a new gap jump. That is an untested next
input family, not a result of this observation.

```sh
python3 experiments/E042-top-clip-force-phase/direct-recovery/geometry/analyze.py
```
