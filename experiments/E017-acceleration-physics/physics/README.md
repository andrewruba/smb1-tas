# Physics audit and transfer

This is the original observation plan. Completed transfer families and results
are documented in [the transfer arm](../transfer/README.md); independent
checks are retained in [verification](../verification/README.md).

Before input trials, replay R000 from its original start with a read-only FCEUX
observer. Record movement state every frame and instruction-entry snapshots in
five diagnostic windows: opening acceleration 195–255, 1-2 clip 3540–3620,
4-2 clip/recovery 6760–6855, 8-4 wall 16145–16190, final startup 17589–17630.
The hooks distinguish chosen friction/caps, skid resets, wall ejections and
stored absolute speed before/after movement. They never write RAM, CPU registers,
ROM or inputs. Symbols come from the byte-identical pinned disassembly.

This observation is not an input-search entry or proof of a possible saving.
Use it to explain source predicates and choose a distinct transferable test.
Transfer families are specified before trials in the linked arm, within the
root's 7,000-entry allocation. Shared harness unchanged.
