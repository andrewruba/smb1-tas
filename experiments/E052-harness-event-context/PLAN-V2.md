# Observer preflight correction; identical gameplay regression

The first invocation, local/experiments/E052/failure-001, failed while serializing
its Lua job: the frozen V1 serializer did not accept the newly introduced
boolean setting. No emulator process launched and no game frames advanced.
Preserve its manifest and the original definition. The separately committed V3
serializer now handles nested booleans; V1/V2 remain unchanged. Synthetic tests
check both true/false values through the actual local Lua host without a ROM.

All inputs, episode horizons, selected events, bounds and acceptance criteria
from PLAN.md are unchanged. `definition-v2.json` replaces only the driver pin,
adds this correction and the revised checker, and pins the failed preflight
manifest. Execute the failure regression in fresh failure-002; children-001
remains unused. The original checker corresponds to the old driver at bf151aa;
use `check_definition_v2.py` with the corrected driver. This is an observer
repair, not a new gameplay history or expansion of the search.
