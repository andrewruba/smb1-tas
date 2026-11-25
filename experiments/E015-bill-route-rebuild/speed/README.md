# Earlier speed, earlier landing, and rebuilt Koopa histories

**16,947 explicit entries / 16,591 distinct movies.** The useful result is a
two-frame-earlier landing at12099, independently replayed by root in FCEUX.
New controller-only continuations preserve full running speed and change cannon
history; none produces an earlier rightward lower Bill or a verified run saving.
This arm investigated the deliberate
braking at 11959–11978, then repaired successive pipe/piranha/velocity failures
instead of treating an unchanged later input sequence as the final test.

The baseline advances 41 pixels over those 20 steps, versus 50 at full speed.
That difference is a diagnostic opportunity, not nine proven avoidable pixels.
The brake lets Mario gain enough height before reaching a tall pipe. Removing it
causes a side collision and destroys horizontal speed. Starting the previous jump
earlier is possible, but shorter holds land in the gap before the next ground.

The first repaired prefixes reach the final cannon approach only 0.75 pixels
behind R000, and were shared with the parallel double-stomp arm for composition.
They are retained as distinct setup states; neither is a verified run improvement.
Shared harness/ROM/emulator files were unchanged. All searches branch from R000,
with each earlier prefix encoded as controller edits. The E015 plan preceded trials.

## Stages and exact bounds

Every listed batch contains an explicit R000 no-op; the automatic additional
baseline row is excluded from the count. Control duplicates and repeated horizons
remain in the counts. The original relevant A holds start11917 (18 frames),11962
(12),11981 (22),12039 (1),12102 (13),12145 (4). Original Left is11959–11963;
original steering also includes R11974, R11976–11979, RB11980 and Left12038.

| Stage | Entries | Branch / horizon | Defined grid before execution |
| --- | ---: | --- | --- |
| `speed-initial-001/002` |1682|11910 /12030|A11917 holds8/10/12/14/16/18; middle jump starts11950–11962 step2,holds2/6/10/14; third11973–11981 step2 held22; steering11959–11980 neutral orRB while preserving A |
| `speed-repair-001/002` |1262|11950 /12030|Brake0–5 frames from11959 with LB; otherwise sustainedRB through12030; middle starts11961–11965,holds8/10/12/14/16/18; third11978–11990 step2 held22 |
| `speed-fine-001…003` |2403|11950 /12030|All32 subsets of the five original Left frames removed to neutral; middle11961–11963,holds10–14; third11979–11983 held22; other steering original |
| `speed-ground-001…003` |1923|11910 /12030|First starts11914 or11917,holds16/18/20/22; middle11955–11962,holds10/12/14; third11974–11982 step2 held22; keep or remove all five Left frames |
| `speed-compose-001` |721|11910 /12280|R000 plus three surviving prefixes × middle pipe jump12037–12040 held1 × Goomba approach12101–12103 held11/13/15/17/19 × A12145 hold4/8/9 |
| `speed-landing-001` |760|11910 /12120|Three surviving prefixes × their11980/11981 jump hold21–26 × following jump12036–12042 held1/2/3/4/8/12, plus three unchanged-prefix controls and no-op |
| `speed-velocity-001` |121|11910 /12280|Four best landing repairs × Left12038 kept/removed/replacedR/replacedRB/relocated12034–12037 or12039–12040 × A12145 hold4/8/9, plus no-op |
| `speed-chain-001/002` |1298|11910 /12105|R000 plus two repaired prefixes × jump12035–12040 × hold0–8 × full A/RA/RBA/LRA masks × Left12038 removed or relocated to jump−1 |
| `speed-fast-001/002` |1538|12030 /12280|Earlier landing prefix; fresh12100/12101 holds6–13 with A/RA/RBA; next jump12140–12147 holds4/8/9/12 |
| `speed-high-001` |481|12030 /12280|Earlier landing;12100 hold6–10; next12140–12143 hold1–24 |
| `speed-low-001` |289|12030 /12155|A12038 held5 creates low-floor landing12088; fresh12089–12092 holds1–24 with A/RA/RBA |
| `speed-low-repair-001` |613|12030 /12280|Low-floor route; sustainedRB12089–12247; A12091 holds10–26 step2; next12127–12143 holds8/12/16/20 |
| `speed-low-history-002` |281|12030 /12135|Initial12038/12039 holds4–8; fresh12089–12095 holds12/16/20/24; sustainedRB12088–12135 |
| `speed-low-compose-001/002` |1262|12030 /12280|Seven full-speed surviving low-floor prefixes, fresh12133–12144 holds8–22; sustainedRB through12247 |
| `speed-low-cross-001…003` |2313|12030 /12280|Two retained low-floor histories × fresh12127–12141 hold1–7 × paired next12160–12170 held7; old12136/12168 holds cleared |

The initial grid has 6 × 7 × 4 × 5 × 2 = 1,680 tuples. Current generator source
and generated config hashes specify every mask and intentional overlap.

## Observed failures and repairs

1. **Removing the brake reaches the pipe too low.** A representative full-speed
   approach reaches X2482.9375/Y126 on11973, then collides on11974 atX2484.4375/Y123.
   Horizontal speed becomes0 and the side-collision timer16. It eventually lands
   on the pipe but the old neutral continuation cannot accelerate it. The next
   grid supplies sustained steering and fresh jump edges; it gets farther, but
   only at slower speed, still behind R000.
2. **Minimal brake changes preserve a few useful states.** Three selected movies
   reach baseline X2616.4375 at12030. One shifts the pipe-exit jump one frame earlier
   (Y123 rather than119); two alter the preceding jump/brake contact while preserving
   endpoint X/Y. Their RAM differs, so they were retained instead of merged by X.
3. **The earlier grounded frame is real, but the gap matters.** Mario is grounded
   after11913, permitting a fresh jump11914, three frames earlier than R000. The
   18/20-frame holds land too low before reaching the next ground and collide with
   its side. A22-frame hold clears the gap but lands one frame later than R000.
   This grid did not test every hold (notably21); root's separate adaptive search
   was informed of the exact grounded frame and this limitation.
4. **The next piranha kills the earlier-exit state.** The original continuation
   reaches X2623.9375/Y135 on12033 and enters the death routine, before the next
   planned jump. Merely retiming12039 cannot repair that. Extending the preceding
   jump hold and retiming the next landing produces live approach states at12120.
5. **An inherited Left pulse now slows Mario in the air.** Four repaired states
   reach12120 atX2836.25, 5.1875 pixels behind, with speed39 rather than40. Original
   Left12038 now occurs in a changed movement state. Replacing/removing/relocating
   it repairs most of that loss. The final two retained prefixes reach12223 at
   **X3098.1875**, versus baseline3098.9375, and lower flight remains12225.

These are finite tested repairs, not an optimality proof. End-state engine8 alone
is not proof of survival: some stalled/falling trials retain it. Short horizon
results are reported as states; only the dedicated observer checks final cannon
flight. No8-3 or full-run savings are claimed by this arm.

## Later repairs and useful setup milestones

6. **Replacing Left12038 with one A frame advances the landing two frames.**
   Clear the original A12039. Koopa demotions remain12059/12073/12089, but Mario
   grounds12099 atX2788.9375/Y144 with raw speed40, versus12101 in R000. Root's
   independent FCEUX trace confirms this exact state. A fresh A12100 can use it;
   leaving the original12102 jump wastes the opportunity and permits deceleration.
7. **Shorter first jumps can preserve speed through the Goombas.** Fresh A12100
   held9 followed by A12142 held9 reproduces baseline X/Y at12180,12208,12223 and
   12240. Lower right flight still starts12225. The12280 endpoint is0.375 pixels
   ahead with speed40 rather than39; this is not a measured level or run saving.
   A12100 held8 plus A12140 held16 avoids Goomba1 and redirects the final
   paratroopa to slot3, but Goomba1 clears12224 and lower flight is12233. Thus the
   new floor timing alone does not solve the final slot/cooldown requirement.
8. **A longer12038 jump opens a different low-floor route.** Holding5 demotes
   Koopa2 on12063 and lands12088 atX2761.4375/Y176 with speed40. The old12102 jump
   dies12093. Fresh jumps12089/12090 die12091;12092 dies12093. A12091 instead
   demotes Koopa4 on12093 and survives. SustainedRB prevents ground deceleration;
   Its held16 variant plus
   A12136 held12 recovers baseline X/Y through12240. This chain generates a lower
   Bill much earlier,12187→**left**12188, because Mario is stillX3011.4375. The
   lower cooldown is11 at12223, so the early allocation does not deliver the
   desired rightward Bill. Koopa2 initially faces left, flips right12080, and its
   eventual slot reuse changes the cannon RNG sampling history.
9. **Skipping Koopa2 changes the schedule again without slowing Mario.** Initial
   A12038 held6/7, or A12039 held6, can skip Koopa2 and demote Koopa3, then use the
   repaired12091/12136 route. Seven prefixes reach12135 at the same full-speed
   grounded X2878.9375/Y176 state. Their final lower right flight is12243, later
   than R000. The movies preserve distinct enemy histories for further composition
   with Goomba clearance work; identical Mario X/Y is not treated as identical RAM.

10. **The final short-jump cross-composition does not recover the stair route.**
    Probes show both retained low-floor histories first ground at12126 and stay
    grounded through12135. Using that earliest window, the final2,310 tuples pair
    fresh12127–12141 jumps held1–7 with a retimed12160–12170 jump held7. All new
    tuples stall or die before the final cannon; the best12280 X is2968.6875.
    None loads the final paratroopa or produces a new lower right Bill. This is a
    bounded failed composition, not evidence that every possible recovery fails.

The planned larger blind extension of short-first jumps was replaced before
execution by probes: firsthold13 hits the stair side12144; secondhold12 hits
Goomba1 lethally12159. The481-entry height sweep then found safe high clearance.
One low-history config was rejected before emulation because it contained edits
past its12135 horizon. The corrected `speed-low-history-002` is counted; the
rejected config is not a trial or emulator failure.

## Retained movies

| Movie | Construction / outcome |
| --- | --- |
| `candidates/earlier-exit-jump.fm2` | First viable intermediate: A11981 moved11980; same X at12030, but later piranha death12033 under old continuation |
| `candidates/different-brake-contact.fm2` | Remove Left11962 and move A11962 to11963; same sampled X/Y at12030, distinct RAM |
| `candidates/later-middle-jump.fm2` | Move A11962 to11963 while retaining original Left; same sampled X/Y at12030, distinct RAM |
| `candidates/repaired-earlier-prefix.fm2` | From earlier exit, hold11980 A24 frames, retain A12039 hold1, replace Left12038 withRB. Default A12102/12145 retained. Lower right flight12225; X at12223 is0.75 pixels behind |
| `candidates/repaired-longer-prefix.fm2` | Hold11980 A25 frames, retain A12039 hold1, remove Left12038. Same0.75-pixel deficit and lower flight12225 |
| `candidates/early-chain-landing.fm2` | Replace Left12038 with A; clear A12039. Ground12099, independently verified by root; original12102 suffix retained |
| `candidates/fast-cannon-approach.fm2` | Earlier landing + A12100 held9 + A12142 held9; baseline cannon approach, lower right12225 |
| `candidates/fast-goomba-avoidance.fm2` | Earlier landing + A12100 held8 + A12140 held16; full-speed avoidance, slot1 clear12224, lower right12233 |
| `candidates/low-chain-repaired.fm2` | A12038 held5, RB12089–12247, A12091 held16, A12136 held12; baseline approach X/Y but lower left12188 |
| `candidates/skipped-koopa2-repaired.fm2` | A12038 held6, RB12088–12247, A12091 held16, A12136 held12; baseline approach X/Y, lower right12243 |

The two repaired movies were passed to the double-stomp search: a small position
change can alter which side of a21-frame disappearance-timer tick the next stomp
lands on. That is a composition hypothesis, not an observed gain in this arm.
Changing their A12145 hold to8/9 can retain Goomba1 and redirect the paratroopa,
but the observed rightward lower flight is12233 and cooldown remains2 at12223.

## Reproduce and audit

Run the generators from repository root with fresh config/output names. Each
uses the unchanged `scripts/try_inputs.py`; all generated batches stay below its
1000-entry limit. Every current generated config and run manifest is hash-pinned
in `run-summary.json`.

```sh
python3 experiments/E015-bill-route-rebuild/speed/generate.py --part 0 --out local/experiments/E015/speed-repro-initial.json
python3 scripts/try_inputs.py --config local/experiments/E015/speed-repro-initial.json --out local/experiments/E015/speed-repro-initial --timeout 180
```

Repeat with part1; `repair.py` has parts0/1; `fine.py` and `early_ground.py` have
parts0/1/2. `compose.py`, `landing_repair.py`, and `velocity_repair.py` each take
only `--out`. The newer `chain.py`, `fast_avoidance.py` and `low_compose.py`
have parts0/1; `low_cross.py` has parts0/1/2. `high_avoidance.py`, `low_chain.py`, `low_repair.py`, and
`low_history.py` take only `--out`. `low_compose.py` reads named candidates from
`speed-low-history-002`, which must be rebuilt or retained first.
Composition uses retained intermediate candidates.
`velocity_repair.py` reads the original named `speed-landing-001` candidates, so
rebuild that folder first or preserve the existing local outputs.

The final-cannon observations reuse E014's unchanged experiment observer:

```sh
python3 experiments/E014-slot-release/observe.py --run local/experiments/E015/speed-compose-001 --out local/experiments/E015/speed-compose-observed-001 --timeout 240
python3 experiments/E014-slot-release/observe.py --run local/experiments/E015/speed-velocity-001 --out local/experiments/E015/speed-velocity-observed-001 --timeout 240
```

`screening.csv` retains compact endpoint observations and movie/RAM hashes for
all16,947 entries. `selected-checkpoints.csv` and `bill-events.csv` retain the
relevant cannon observations. `chain-summary.csv` and `chain-checkpoints.csv`
record the new landing and Koopa-demotion evidence. Thirteen read-only E010 probes explain the specific
failures; their movie/trace hashes and local folder paths are in `run-summary.json`.
The one attempted probe of a wrong candidate path failed before emulation and is
excluded. All26 completed harness runs pass repeated-baseline restoration;
eleven cannon observers, four chain observers and all thirteen probes have valid
recorded hashes.

`python3 experiments/E015-bill-route-rebuild/speed/summarize.py` rebuilds this
arm's evidence from those original named folders. It asserts counts and hashes.
No FCEUX replay was run by this arm; root owns and catalogues the independent
early-landing verification. The shared harness remains unchanged.

## Timing/RNG alternatives inspected before choosing the speed arm

The pinned source's pause routine sets a43-frame debounce. With the latch-clear
frame, earliest ordinary unpause is45 input frames after pausing (`prg.asm:199–234`).
The LFSR advances while paused, but gameplay/interval timers/FrameCounter stop
(`119–158`). This changes RNG relative to movement at a substantial time cost.
It was not tested here because a one-frame cannon opportunity does not justify
assuming recovery of that cost.

`InitializeArea` clears RAM through$074B, including cannon records/timers and
all enemy horizontal fractions (`2135–2143`, `2254–2273`). Therefore ordinary8-1
history does not preserve those variables into8-2. Same physical arrival time
without different NMI execution gives the same LFSR; enemy vertical positions do
not directly reseed it. Earlier inputs can change which slots sample RNG and
when, which remains the mechanism used by these searches. A CPU-overrun/lag
strategy would require direct evidence of altered NMI execution; no such effect
was assumed or demonstrated here.
