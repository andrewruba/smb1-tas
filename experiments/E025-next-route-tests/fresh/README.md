# E025 fresh collision and castle-slot gates

These diagnostics replay existing movies without changing inputs. They use
the verified PRG0 source and pinned FCEUX2.8.0, NTSC/original PPU. The shared
bounded harness does not expose instruction-level allocator returns or the
coin early-return path, so `observe.py`/`observe.lua` are experiment-local
read-only observers. Every output directory is new and isolated. No ROM,
gameplay-memory, register or savestate writes occur.

The committed E025 plan authorizes existing-movie diagnostics, then at most64
explicit entries per fresh lead only after useful geometry/state is observed.
Exact input families require a separate commit before execution.

## Castle allocation observations

The castle loader calls `FindEmptyEnemySlot` and ignores its failure carry
(`prg.asm:3317–3331`,3472–3482). Five occupied normal slots would return X5 and
replace the pole flag in special slot5. Engine4 then skips the slide, but
engine5 still performs the castle walk (`4631–4647`,4654 onward).

The observer captures the castle-specific return at `$9852` before PLA, so
CPU X and carry still give the allocator result. `$9868` captures the completed
star creation; `$99CF` captures pole-flag creation. All six flags, IDs, states
and positions are recorded at those instructions and in the local frame trace.
After-frame slot5 changes are separately labeled; they are not presented as
instruction-level events.

Successful unchanged observations are `fresh-r000-001` (through17868),
`fresh-slot3-002`, and `fresh-direct-002` (both through13400), under ignored
`local/experiments/E025/`. The earlier slot3/direct `001` launches timed out
with empty CSV files. Unchanged serial retries completed; no observer defect
was established. Preserve those failed manifests separately. These are
observations, not input trial entries.

R000's8-2 castle call at12415 and the direct-no-fireworks call at12309 both
find only three occupied normal slots, returning X3/carry0. Star creation then
raises occupancy to four; that later count is not a one-object deficit at the
allocation call. R000's8-3 call at14461 finds zero occupied normal slots and
returns X0/carry0. None replaces slot5's pole flag.

The direct route does have four occupied slots during12250–12269, but loses
slot4's Buzzy Beetle at12270: X3030, camera3104, moving right at0.5 pixels/frame.
The source's offscreen check (`10168–10196`) gives a cutoff of camera−73 for
ID2, because its Piranha comparison leaves carry clear before SBC `$48`.
The resulting cutoff3031 is consistent with the observed clearing; no
erase-instruction hook was recorded, so that causal explanation is an inference.
At the castle call39 frames later, camera3201, both slots3 and4 are empty.
Keeping the Buzzy alone would still require another fifth object. The four-slot
count after the call includes the newly created star and cannot satisfy the
loader's earlier condition. This is not an affordable one-object-deficit setup
established by the observed route.

The E016 `upstream-slot3-lower-tie.fm2` movie does not reach the8-2 castle loader
under its inherited continuation. Its camera stalls at3157, then it dies and
restarts. The previous E016 original-start verification ended at12300 and
validated a lower-Bill timing tie, not an ending. Four occupied normal slots
earlier near12223 therefore do not establish a nearby castle-load setup.
No castle input family is earned by these observations.

## Coin geometry and the observed omission

The observer records all13 collision-buffer rows immediately after each
renderer-column write (`$9503`, `prg.asm:2786–2815`), together with world and
physical column numbers. This avoids interpreting decorative tiles or a
two-page buffer alias as a distant level map. Column snapshots describe the
loaded tiles; collection snapshots give actual live collision samples.

R000 has a concrete useful-to-investigate corner in4-2: coin tile X464/Y192
is immediately left of brick X480/Y192, with further bricks above that right
column. At6788, small Mario's left-foot sample collects that coin while the
right-foot and right-side samples contain brick `$52`. `HandleCoinMetatile`
returns without the remaining background checks (`11185–11201`,11339–11342).
Read-only counters confirm no later foot/side/landing/ejection call that frame.
The coin is erased in the after-frame snapshot.

This is not a new gain: R000 already lost speed at6785, three frames earlier.
At6788 it remains X470.375/Y163 with speed0; ordinary clip/ejection progress
continues afterward. The first side contact at6785 has Y151, while collecting
the corner coin with a foot requires Y160..175. Earlier collection can also
consume the coin before the wall is reached, so a lower jump is not sufficient
by itself. The decisive question is whether the collection and first wall
contact can coincide while useful speed remains.

## Coin input pilot, defined before execution

Parent R000 SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
Branch after6769; end6843. Starting state: world3/level1/type2, engine8,
grounded, X429.4375/Y176, raw speed38, force128, facing2, camera317, side timer0.

Use one inherited noop plus jump starts6770,6771,6772,6773 crossed with A holds
1,2,3,4:17 explicit entries. Clear and replace only A during6770–6776, preserving
all other controller bits, every later input, controller2 and original reset.
Grid point6771/hold4 equals R000, so this is15 changed movies plus two
baseline-input entries,16 distinct movies total. Automatic direct/restored
baseline controls are separate.

This differs from E008's top-parent jump6772–6776/holds9,11,13/backward-steering
family. It targets the low R000 corner with the verified coin early return.

The native observer is a local copy of E023's fixed-input restoration observer,
extended with the actual coin/neighbor bytes at `$067D` and `$064E/$065E/$066E/$067E`.
These per-frame coin/neighbor observations are not supplied by the shared
bounded harness; input validation/export still uses that harness's parser.
It checks full prefix replay/restoration and exports original-start movies.
The shared input parser validates edits and preserves simultaneous directions.

First score the coin's disappearance at the actual corner while speed is
retained, before an earlier side-ejection reset. Observe X/Y/fraction, speed,
force, side timer, camera and jump acceptance. A selected success requires
instruction-level FCEUX confirmation of the coin path, rather than treating a
vanishing byte as sufficient proof. Next screen the6843 exit against R000
(X534.625, camera402, speed40) and the retained E008/E017 top route, accounting
for the required camera separation. A local coin effect alone does not earn
a continuation or beat E017's warp-ready7238/8-1 at7933. No speculative expansion.

```sh
python3 experiments/E025-next-route-tests/fresh/coin_generate.py --out experiments/E025-next-route-tests/fresh/coin-config.json
# Execute only after this exact family is committed and released for trials:
python3 experiments/E025-next-route-tests/fresh/coin_native.py --config experiments/E025-next-route-tests/fresh/coin-config.json --out local/experiments/E025/fresh-coin-001
```

## Completed pilot and independent negative replay

The exact family was committed in `ee922f6` before execution. All17 entries and
two automatic direct/restored controls completed in `fresh-coin-001`. The two
baseline-input entries match the direct baseline's entire trace and terminal
2KiB RAM. All exported movies match the declared A-only edits exactly.

**No entry passes the coin/contact gate.** Every entry's first side ejection
is6785, before its corner coin is collected. The closest height is
`j6770-h1`: Y157 at6785, three pixels above the Y160 threshold, with speed
already reset. It collects the coin at6786, with raw speed254 meaning signed
−2, not a fast positive speed. All15 changed movies remain near X466 at6843.

| Comparison at6843 | World X | Y | Raw speed | Camera |
| --- | ---: | ---: | ---: | ---: |
| R000 / two unchanged pilot entries |534.625|176|40|402|
| Closest new contact `j6770-h1` |466.25|176|2|357|
| Retained E017 nine-frame route |558.9375|112|40|426|

The earlier E008 top parent is X554.8125 at6843, and its faster-contact state is
X556.5 but needed a middle-route repair. The E017 comparison above includes
that repaired top-route line; a local lead over R000 alone would not establish
a new best. This pilot does not even produce such a lead.

Moving A one frame earlier is unavailable from this fixed prefix: at6768
Mario is airborne at Y173, then lands at6769/Y176. Thus6770 is the earliest
fresh jump here. Changing the preceding hop would be a different, untested
family; none is authorized or inferred useful by these results.

The retained [negative representative](candidates/j6770-h1.fm2), SHA256
`53cf93114da727cb45bd2939c36cb3a8346873a6709b5e5aa809295c552c837c`, was independently
replayed from original start through6843 in pinned FCEUX. It confirms the6785
speed reset and6786 coin early return. All71 common RAM fields match native
over74 frames; the R000 native control separately matches the unchanged
original-start FCEUX trace over the same74 frames. `coin_verify.py` uses the
original immutable `observe.lua`; it introduces no gameplay edits.

The complete R000 diagnostic records71 coin collections and89 loaded coin
tiles. Only the4-2/X464,Y192 collection has the observed later brick probes
needed for this pilot. Other loaded adjacencies alone are not evidence of a
useful clip. The traversed8-4 areas contain no loaded coin tiles in this trace,
so no coin shortcut at the raised-pipe contact was identified.

Both fresh leads stop here: zero castle input entries,17 coin entries, zero
repairs. These finite failures do not establish global impossibility. No
new section timing or full-run gain is claimed.

Compact [evidence](evidence/summary.json) retains exact source/movie/tool/output
hashes, all castle allocator snapshots, slot5 changes, loaded coin adjacencies,
coin samples, all17 pilot outcomes, controls and native/FCEUX comparisons.
[Results](results.csv) separate unchanged observations from input entries.
Full traces, collision-buffer maps and failed-launch manifests remain local.

```sh
python3 experiments/E025-next-route-tests/fresh/catalog.py --check
```

The default also checks; `--write` creates absent evidence once and refuses
replacement. Reproduction requires the named local output directories.
