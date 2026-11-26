# E046 predecessor and retimed launch audit

This is a source/evidence rationale, not new gameplay evidence. The frozen
`definition.json` pins the verified disassembly, listing, historical full RAM,
loaded-column evidence, parent movie and runtime.

The revised branch is R000 after16035: X2101.0625, Y144, grounded, raw40,
force232, facing1, camera1989 (E025 `fresh-r000-001/trace.csv`). E044 only extends
A on the original16037 jump to5/6/7; its31 recovery cases begin16085. E007/E018
later raised-pipe families begin after this proposed floor/ascending contact.
This pilot changes the initial launch and a second fresh jump.

## Rejected prerequisite, before any trial

The original eight-entry proposal assumed running off without jumping. Existing
E044 `observed-001/geometry-ram.csv` reveals active Piranha slot2 (ID13) at
X2120/Y152. At16039 its bbox is relativeX124..134/Y166..172; a no-hop Mario
would have bbox115..125/Y164..176. The eligible FrameCounter242 collision
routes ID13 directly to `InjurePlayer` in `HandlePECollisions`
(`prg.asm`10505–10522). The original run-off proposal was neither frozen nor
executed. Its predicted floor16063/second-jump16064 has no valid prerequisite.

A minimal clearing jump16036 held1 instead predicts floor16064; jump16037
held1 predicts floor16065. Their16039 playerY126/129 clear the plant. The
changed histories therefore use these two clearing jumps, followed by fresh
jumps16065/16066 held32. Both use RB through16133 to preserve horizontal speed.
Unlike the original grounded Left16036, both histories retain facing1.
These clearing landings and second jumps are source predictions to measure.

## Collision and physics gates

Observed geometry from E025 `fresh-r000-001/columns.csv` visit15 and E044 full
RAM: pipeX2112..2143 has top176 (playerY144); floor208 resumes at2144; next
pipeX2272..2303 has top160 (playerY128). Small Mario feet probe X+3/+12,Y+32;
side probes use X+2/+13,Y+24. `DoFootCheck`/`LandPlyr`
(`prg.asm`11180–11240) require nonnegative vertical speed and foot-probe row
nibble below5, then align playerY to16 pixels. Pipe milestones bound integer
playerX2260..2300, with groundedY128 or interiorY144; raw speed is recorded,
and a separate milestone requires raw40. Full trace retains every ground
transition16035–16135 even when a narrower milestone does not match.

`CheckForJumping`/`InitJS` (4910–4974) require fresh grounded A; cache40 selects
initial vy−5, fraction/dummy0 and forces40/144. `JumpSwimSub`4755–4773 retains
force40 only while rising with continuous A; at zero/downward speed it switches
to144 even with A held. `ChkForPlayerInjury`10555–10570 permits a rising or
zero-speed stomp on ID14 when PlayerY+12 < EnemyY. `ChkForDemoteKoopa`
10661–10678 and `SBnce`10695 demote14 to0 and set player vy−4 without resetting
gravity/fractions/dummy.

Historical enemy boxes locate the first eligible slot0 overlap at16069:
relativeX122..134, Y181..193, pre-movement enemyY172. Collision precedes that
enemy's movement. The predicted second jumps16065/66 give playerY152/156,
passing the bbox and Y+12<172 gates. Incoming vy−5 becomes−4, reducing upward
speed; force40 remains. The exact retained-gravity milestone requires the
prior ID14, rising speed/force40, then ID0/vy−4/force40 at integerX2186 and
Y152..156. This tests a mechanism, not a predicted higher pipe landing.

Predicted maximal-held bounce positions at16099 are Y138/135 respectively.
Neither is a clean full-speed Y128 pipe-top landing prediction. The first
floor, slot0/slot1 contacts, pipe/interior support and exact16069/16099 snapshots
are retained to determine whether a concrete continuation is worth defining.
Both changed full movies are retained even if their inherited suffixes fail.

## Scope and scoring

Earlier support alone would not solve the later raised wall. A full-speed jump
from the latest support on the Y128 pipe can start16115. A maximum-held jump
fromY128 has Y81 atage45, Y93/97 at48/49 andY117 at54 because gravity switches
after its apex. The next wall needs at least48 capped updates from that support
edge. A different contact or motion would need actual evidence; this is not a
global impossibility claim.

The scored section uses the existing E044 correct-room predicate:
world7/level3, mode1/task3/engine8, area3, pointer101, entrance12, Xpage12.
The independent R000 reference is16354. All episodes continue through16420
with original suffix restored from16134. Contact diagnostics are not timing
gains; no new continuation or displayed-finish claim belongs to this pilot.
