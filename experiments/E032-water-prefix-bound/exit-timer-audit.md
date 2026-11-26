# E032 water exit and initial-entry timer audit

This post-search audit reads verified source and retained E012, E019 and E025
observations. It adds **zero controller histories, zero emulator runs and no
model cases**. It does not extend E032's noncolliding startup model to geometry.
No new finite input family is justified by the inspected entry mechanism.

## Initial low-nibble-zero entry

The proposed state is integer X1088, grounded Y112, facing1, with the first
side-pipe activation occurring there. `PlyrPipe` skips writing the ordinary52
timer when X's low nibble is zero (`prg.asm:11303–11325`). However,
`ChangeAreaTimer` starts at **zero**, not at an already useful remaining time.
`SideExitPipeEntry` calls the automatic movement and then unconditionally
decrements this byte (`4517–4525`). Zero therefore becomes255; the transition
occurs after256 such updates, versus52 normally. Skipping the initial write
would add204 updates before the same loading sequence. This is source-derived
arithmetic, not a replay of the hypothetical inside alignment.

The retained independent FCEUX evidence confirms the missing prerequisite:

- E019 early-one records all576 frames17425–18000 in water engine8 with
  `change_timer=0`. At17425 it has X1074.0625/Y112/facing3; at18000 it remains
  X1074.625/Y112/facing1 without entry.
- Early-four enters at17434 with X1075.0625/Y112 and timer52; the next two
  samples contain51 and50.
- Late-eight still has timer0 before its entry at17595, then52,51,50.

`InitializeArea` and `InitializeMemory` clear `$06de` (`2135–2145`,
`2254–2276`). The ordinary source setters are the side-entry values160/52
(`11303–11337`) and vertical-entry value48 (`11497–11513`). Both valid entry
paths commit their respective engine routine. Normal engine2 no longer runs
background collision (`11100–11107`), so it cannot refresh or revisit the
side-entry predicate. No controller-reachable timer primer was identified on
this water route. This excludes ordinary setter paths, not an arbitrary
unshown object-state or indexing mechanism.

## Geometry and approach-state constraints

E025 visit17 loaded columns0–79 contain only metatiles
`00,12,13,14,15,62,6b,6c`. The starting pipe at X48–79 has decorative tops12/13,
not the10/11 pair required by `HandlePipeEntry` for Down entry. The sole water
exit occupies X1088–1103: top6b at Y112–127, bottom6c at Y128–143, and solid62
below at Y144. Column67, X1072–1087, also has solid support from Y144 downward;
column69 onward is solid from Y96 downward. The object stream's page4 `$45,$09`
creates this one-column exit (`levels/objects.asm:504–509`, `WaterPipe`,
`prg.asm:3340–3348`).

For small Mario, side probes add2/13 in X and24 in Y; feet add3/12 in X and32
in Y (`12295–12308`). Swimming background collision first sets player state1
(`11108–11118`). Entry then requires state0 and facing exactly1
(`11287–11301`), so ordinary entry needs a same-pass foot landing. Landing
aligns Y to a16-pixel boundary (`11221–11235`). Only grounded Y112 makes the
small side probe reach the exit's bottom row128–143. A different supported
height cannot move the ordinary right-probe threshold earlier than integer
X1075; a left-probe entry instead needs X at least1086.

The hypothetical X1088/Y112 pose has compatible terrain: its feet sample
solid row144 and its left side samples6c at X1090/Y136. **Controller reachability
of that pose remains unverified.** E012's retained X1089.8125/Y80 failure is
roof support, whose side probe samples Y104; it is not evidence of this inside
state. An approach from above or repeated inner correction would require a
separate demonstrated contact sequence. Even if reached, the zero-timer
underflow blocks its proposed timing payoff without an additional prerequisite.

Entry checks facing, not moving direction or a Right-button requirement.
Approaching backward therefore does not itself select a faster animation.
The timer choice depends only on whether camera page is zero: the alternatives
are160 or52, never a shorter positive delay (`11310–11315`).

## Measured transition duration and carried state

Joining E012's two complete water effect tables to its compact screening by
`(batch, trial_id)` yields **730 successful explicit entries**, all exactly174
frames from first engine2 to correct final-room control:

| First engine2 frame | Successful explicit entries | Entry-to-control duration |
| ---: | ---: | ---: |
| 17415 | 626 | 174 |
| 17416 | 72 | 174 |
| 17417 | 16 | 174 |
| 17423 | 12 | 174 |
| 17424 | 4 | 174 |

These are existing bounded-family observations, not730 new trials or proof
that every conceivable transition state behaves identically. E012 tested1794
explicit late-water entries; E019 separately tested12 direction repairs.

R000's retained trace records engine2 at17415, task0 at17467, final-room setup
at17493 (X56/Y240 relative to page16), and normal control at17589 (Y144).
`EnterSidePipe` replaces movement inputs (`4532–4546`); alternate-entry mode2
then sets the new starting position and moves upward by1 until Y<145
(`2324–2355`, `4309–4320`). Initialization clears horizontal speed, force,
positional fraction and other ordinary movement state. Thus carrying water
acceleration, facing or previous A state through this ordinary transition
does not provide a new final-room startup state. This is not a claim that all
RAM, including score/clock/random state, is identical between arbitrary movies.

## Other water collision writers

The already retained downstream audit supplies the separate source and trace
scope: R000 advances exactly1.5 pixels on every frame16749–17414, with raw24,
collision255 and side timer0. The positive `ImpedePlayerMove` correction is
available only at signed speed at most zero, clears speed and adds at most1
pixel including ordinary movement (`11547–11589`). Floor alignment and ceiling
response do not add X (`11153–11235`). Those ordinary branches cannot beat a
capped update from the same starting position.

The loaded route has no coin, climbable or spring tile; its actual water
object stream does not install whirlpools. Observed enemy IDs7,13,27,29 are
squid, plant and firebars, not carrying platforms. Water enemy contact reaches
injury before the land-stomp branch (`10505–10619`); R000 is small Mario.
See `evidence/downstream-audit.json` for the earlier source-range hashes,
zero whirlpool-record snapshot and precise exclusions. No new supported
enemy/platform displacement was identified here.

## Retained provenance

All paths below are repository-relative. `local/` evidence remains local-only.
Hashes are SHA256 of the exact files read for this audit.

| Path | SHA256 |
| --- | --- |
| `local/experiments/E019/fceux-underwater-early-one-001/trace.csv` | `6aede943ccfbc0b7b7da57f65e4ddc6d639ee816c3d0a3d58bbd3555e74b00c1` |
| `local/experiments/E019/fceux-underwater-early-four-001/trace.csv` | `ae723ebe9765c750497b96eab98088e11844320e899b97d93804457b01c47310` |
| `local/experiments/E019/fceux-underwater-late-eight-001/trace.csv` | `4404b97a815d3303f27fe7b8661ed88a666a72b633f742927b34f625903b0f1c` |
| `experiments/E019-code-inconsistencies/underwater/candidates/early-one.fm2` | `66c34e236eb223fa017b6c4fe940842cd1afbcc4f6164bd912681d4a6af0d73d` |
| `experiments/E012-weird-code-effects/evidence/screening.csv` | `2ea17cfead77c6a6db064946b370502c01bf861efef5248e8c29ab3a0e5171de` |
| `local/experiments/E012/effects-002/water-0/effects.csv` | `3539189e5d8c1cc87cedd434922a48bfd1d187ac95cf136ea76aece1773a753d` |
| `local/experiments/E012/effects-002/water-1/effects.csv` | `8d80e521625984204e5b12504bea51365b824925f1d3b9ba8c4f827236cca17d` |
| `local/experiments/E025/fresh-r000-001/trace.csv` | `558082d7de5a2e64159893bd3df96615c9a5f66593e85c964a45489f894a919c` |
| `local/experiments/E025/fresh-r000-001/columns.csv` | `4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477` |
| `external/smb1-disassembly/src/prg.asm` | `01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137` |
| `external/smb1-disassembly/src/levels/objects.asm` | `b9fbea0d03404a66977e3f4f400db56e48ece23f104da5e5d383683573b3198b` |
| `external/smb1-disassembly/src/levels/enemies.asm` | `6757f4541c62467555302e26135faad42ef2ecc4ae6a267b29ad20c52615efe2` |

The current conclusion is limited: the initial nibble-zero skip cannot save
time with the observed zero timer, and no ordinary alternate entry or carried
physics branch supplies the missing prerequisite. Inside alignment is not
declared impossible, and no global route-optimality or new finish claim is made.
