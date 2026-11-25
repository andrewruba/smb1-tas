# E014 — Free the earlier lower-cannon slot

## Planned experiment

Parent: R000; follow-up to E013. Baseline slot1 holds a Goomba until12199,
then a green paratroopa loads into it at12208. At12223 that occupied slot would
select lower cannon3; slot0 fires one frame later. Try avoiding/delaying the
Goomba stomp, changing earlier enemy assignment, or changing parser/camera
history so slot1 becomes available in time. Preserve Mario's right-safe integer
X>=3097 at direction selection and a zero cannon3 timer.

Allocate at most10000 explicit input trial entries in finite generated batches.
Start with widened12145/12168 jump/contact grids and paired steering around
Goomba contact; branch no later than12120 (earlier for earlier-history families).
Use existing shared input harness unchanged. Observe all slots, first paratroopa
assignment, slot checkpoints, cannon timers, accepted rightward lower-Bill
flight and pit/death/life-loss state through12280 or12400. Reuse existing E013
read-only tooling where appropriate; any additional observer stays local toE014.

First inspect targeted slot histories, then adapt promising states/continuations
through correct8-3 readiness (R00013122, initial horizon13250). A free slot alone
or earlier rejected/leftward allocation is not a saved frame. Keep temporarily
slower setup states when they change assignment. Verify selected representatives
from movie start in pinned FCEUX. Only controller inputs may change; no game RAM,
ROM or emulator modifications. No record promotion without full calibrated replay.

## Results

Planned; exact bounds and outcomes will be recorded after trials.
