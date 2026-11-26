# Four-vine source inventory

Read-only decoding of byte-identical disassembly revision
`1cc3c92cbbe8cda44903657f3da332688e806a89`. No emulator evidence is implied by
this inventory. Positions are integer world pixels. Object spans include both
endpoints; Y is screen coordinate including the32-pixel status area.

| Level | Vine block | Facing0 target | Nearby obstacle geometry | Straightforward camera range | Flag X |
| --- | --- | ---: | --- | --- | ---: |
| 6-2 | 1296,80 | 1434 | Pipes1344–1375/top176 and1392–1423/top112; target clears both | 1195–1287 | 3456 |
| 3-1 | 2096,80 | 2234 | Gap2048–2111; staircase2176–2271 with tops192,176,160,144,128,112 | 1995–2087 | 3200 |
| 2-1 | 1328,80 | 1466 | Q-block row1360–1407/Y144; target6px before gap1472–1535 | 1227–1319 | 3200 |
| 5-2 | 1360,80 | 1498 | Brick row1424–1471/Y128; target inside gap1472–1535 | 1259–1351 | 3200 |

Object source: `external/smb1-disassembly/src/levels/objects.asm`:148–165,
167–183,231–244,347–362. Page handling and object decoding: `prg.asm`:2833–3068.
Y conversion is row*16+32 at3907; length low nibble is an inclusive counter
at3870. Hole renderer3805–3836 clears from row8 downward. Staircase3712–3730
starts at the last table entry and rises one row per column. Main terrain is
Y208/224 from header terrain type1, except hole objects. Pipe height/rendering
is3425–3468; each pipe is two columns wide.

`PutPlayerOnVine`11427–11457 zeros speed/force, then uses facing to index the
placement tables. Facing0 uses byte138, so result is `(column*16+138)%256`.
Pointers here are05d1/0503/05d3/05d5; none equals0500, so none takes the page
rewrite. Facing3 instead gives vineX−1. Neither places Mario near these flags.

The camera lower bound is target−239; the usual right clamp writes
camera-right−16 (`ScrollHandler`4217–4247). The upper bound shown is vine−9,
which leaves at least16 pixels after the normal side move tovine+7, passing
the low-byte facing2 override at11433–11439. These ranges are sufficient,
straightforward geometry, not necessary reachability bounds. Actual scrolling,
collision-buffer loading and attachment must be observed.

A useful initial main-level attachment window isY32–55: bottom side probes
add24 (`BlockBuffer_Y_Adder`12300), while stock vine cells occur above their
Y80 blocks. Y<32 contact sets engine1 auto-climb (`VineCollision`11418–11425),
so cloud-area transitions should be tracked separately from an active obstacle
skip. Placement resets horizontal speed, making the5-2 gap a continuation
problem even if the position itself is retained. The6-2 pipe geometry is the
strongest immediate obstacle-crossing hypothesis, followed by3-1's staircase.
