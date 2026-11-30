#!/usr/bin/env python3
"""Check the measured E594 7146 approach with the existing dry foot model."""

from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1]/"local/experiments/E594/source"
MODEL = HERE.parent/"E450-four-two-plant-free-source-camera-hold/contact.py"
spec = spec_from_file_location("source_contact",MODEL)
contact = module_from_spec(spec)
spec.loader.exec_module(contact)
carry, recovery = contact.carry, contact.recovery
ORIGIN, GATE = 7146,7160


def run():
    name = "vine-7005"
    receipt = carry.load(OUT/"run.json")
    assert receipt["status"] == "complete"
    assert carry.digest(OUT/"trace.csv")==receipt["outputs_sha256"]["trace.csv"]
    movie = OUT/"candidates"/f"{name}.fm2"
    assert carry.digest(movie)==receipt["candidate_sha256"][movie.name]
    tape = {f:row for case,f,row in carry.observed(OUT) if case==name and ORIGIN<=f<=GATE}
    start = tape[ORIGIN]
    assert (carry.x16(start),start[0x57],start[0x750:0x752]) == (21241,40,bytes((47,0)))
    recovery.FIRST, recovery.MAX_ADVANCES = ORIGIN,6_000_000
    recovery.future_reach = contact.foot_reach
    tiles = recovery.terrain(start)
    collision = recovery.collision_model(tiles)
    for frame in range(ORIGIN,GATE+1):
        assert not tape[frame][0x3a1] and not tape[frame][0x723] and recovery.terrain(tape[frame])==tiles
        if frame>ORIGIN:
            assert recovery.check_pair(tape[frame-1],tape[frame],collision) is not None
    model = recovery.screen({recovery.state(start):name},collision)
    return dict(start=carry.pose(ORIGIN,start),matched=GATE-ORIGIN,ordered=model)


if __name__=="__main__":
    print(json.dumps(run()))
