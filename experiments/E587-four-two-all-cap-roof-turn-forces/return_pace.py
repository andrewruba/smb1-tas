#!/usr/bin/env python3
"""Bound ordinary 4-2 return movement from all matched right-pipe forces."""

from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
import json

from cap_forces import E579, EXP, HERE, LOCAL, carry


spec = spec_from_file_location("e486_pace", EXP / "E486-four-two-late-return-preparation/preparation.py")
prior = module_from_spec(spec)
spec.loader.exec_module(prior)
SUPPORT, CHECK, GATE = 7660, 7670, 7710


class Bound:
    def __init__(self, tail):
        self.tail = tail
        self.states = 0
        self.moves = 0

    @cache
    def from_motion(self, remaining, motion):
        self.states += 1
        assert self.states <= 2_000_000
        if remaining == 0:
            raw = motion[0]
            return prior.west_allowance(raw, GATE-CHECK), self.tail[GATE-CHECK][raw][0]
        ordinary = corrected = prior.UNREACHED
        for args in prior.CHOICES:
            self.moves += 1
            assert self.moves <= 12_000_000
            after = prior.restart.advance(motion, args)
            regular, contact = self.from_motion(remaining-1, after)
            ordinary = min(ordinary, after[0] + regular)
            corrected = min(corrected, after[0] + contact)
        return ordinary, corrected


def run():
    tile, terrain_sha = prior.return_path.terrain()
    witness = E579 / "candidates/earlier-offset-return.fm2"
    pinned, trace = carry.pin_samples(witness, LOCAL / "E579/fceux-earlier-offset-return")
    known = carry.load(E579 / "return-evidence.json")["pinned"]
    assert (trace, carry.digest(witness)) == (known["trace_sha256"], known["movie_sha256"])
    reference = prior.stairs.pose(pinned[SUPPORT])
    best = carry.load(HERE / "evidence.json")["comparisons"]["7632"]
    assert best["cutoff"] is None and best["best_x"] == reference.x/16
    assert best["other_motion_at_best"] == [[reference.motion[0], *reference.motion[2:]]]
    assert best["forces_at_best"] == list(range(0, 256, 4))
    scalar = prior.scalar_moves()
    probes = prior.check_opening_probes({"e579": (SUPPORT, pinned)}, tile, scalar)
    table, correction_checks = prior.correction_tail(scalar, GATE-CHECK)
    bound = Bound(table)
    per_force = {}
    for force in best["forces_at_best"]:
        motion = (reference.motion[0], force, *reference.motion[2:])
        ordinary, corrected = bound.from_motion(CHECK-SUPPORT, motion)
        per_force[force] = dict(clean_x_on_7710=(reference.x+ordinary)/16,
                                with_late_correction_x_on_7710=(reference.x+corrected)/16)
    passes = [force for force, result in per_force.items()
              if result["clean_x_on_7710"] < carry.x16(pinned[GATE])/16]
    return dict(terrain_sha256=terrain_sha, e579_trace_sha256=trace, checked_opening=probes,
                exact_states=bound.states, exact_moves=bound.moves, correction_checks=correction_checks,
                projected_after_7670=per_force, more_west_than_e579=passes)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
