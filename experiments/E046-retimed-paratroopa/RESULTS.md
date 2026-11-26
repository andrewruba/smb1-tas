# E046 pilot results

Both changed histories confirm the predicted ascending stomp with gravity40,
but neither reaches the intended next room under its defined continuation.
This is a native mechanism finding with no measured section gain.

| History | First floor support | Stomp16069 | Pipe contact16099 | Continuation through16420 |
| --- | --- | --- | --- | --- |
| j16036-h1 → j16065-h32 | 16064, X2173.5625/Y176 | Y152, vy−4, gravity40 | Y138, raw speed0 | First death signal16267; engine11 at horizon |
| j16037-h1 → j16066-h32 | 16065, X2176.0625/Y176 | Y156, vy−4, gravity40 | Y135, raw speed0 | No death signal; still in source section at X2346.625/Y77, raw24 |

Both clear the initial Piranha and maintain raw40 through16098. On16069,
slot0 changes ID14→0 while Mario retains gravity40; the prior sample has
negative vertical speed. Their bounce apexes are Y117/118. On16099 both end
atX2260.0625 with cached speed40, collision254 and side timer16. Neither
records pipe-topY128 or interiorY144 support in the defined16099–16133 window,
nor a slot1 stomp in16070–16100. Baseline and exact no-op reach the correct
room at16354; both changed histories miss it through16420.

The two complete movies are retained as mechanism witnesses:

- [Earlier clearing hop](candidates/j16036-h1-j16065-h32.fm2)
- [Later clearing hop](candidates/j16037-h1-j16066-h32.fm2)

[Compact evidence](evidence/results.json) contains their complete hashes,
selected state/RAM hashes, terminal states and run provenance. The clean
launch was `9e229ea3ac384233fa7182685d3c4b84c55aee7a`; raw output remains in
`local/experiments/E046/pilot-001`.

Independent read-only checks pass all20 definition pins,7 runtime hashes,
8 output hashes and4 byte-exact original-start exports (3 distinct movies).
There are508 trace samples and16 milestone records. No-op and baseline match
all2048 bytes in132 stored snapshot pairs. Each also independently matches
historical E044 in126 overlapping trace samples,4 events and1 terminal
snapshot:262 complete RAM pairs across both controls. These counts include repeated frames
across trace/milestone/terminal outputs. The worker additionally reports385
successful baseline replay comparisons. Counters match4 logical episodes,
1 replay control and17,960 total updates; runtime was1.179 seconds.

No new FCEUX replay or displayed-finish verification was performed. This
conclusion covers only the two declared histories and their inherited suffixes;
it does not close other recoveries. The rejected no-hop proposal was never run.
