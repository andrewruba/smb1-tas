# Physics audit and transfer

Before input trials, replay R000 from its original start with a read-only FCEUX
observer. Record movement state every frame and instruction-entry snapshots in
five diagnostic windows: opening acceleration195–255, 1-2 clip3540–3620,
4-2 clip/recovery6760–6855, 8-4 wall16145–16190, final startup17589–17630.
The hooks distinguish chosen friction/caps, skid resets, wall ejections and
stored absolute speed before/after movement. They never write RAM, CPU registers,
ROM or inputs. Symbols come from the byte-identical pinned disassembly.

This observation is not an input-search entry or proof of a possible saving.
Use it to explain source predicates and choose a distinct transferable test.
Any such family will be specified here before trials, within the root's7000
entry allocation. Shared harness unchanged.
