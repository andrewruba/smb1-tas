#!/usr/bin/env python3
"""Validate the research catalog and regenerate its index and README chart."""
import argparse
from datetime import datetime, timezone
import hashlib
from html import escape
import json
from pathlib import Path
import re

CATEGORY = "nes-smb1-ntsc-warps"
METRIC = "tasvideos_ntsc_warps_frames"
EXPERIMENT_STATUSES = {
    "planned", "active", "paused", "no_gain", "partial_gain",
    "candidate", "promoted", "completed", "inconclusive",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def timestamp(value):
    require(isinstance(value, str), "A concrete ISO date/time is required")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed.astimezone(timezone.utc)


def relative_file(root, directory, value, required=True):
    require(isinstance(value, str) and value, "A relative file path is required")
    require(not Path(value).is_absolute(), "Catalog paths must be relative")
    path = (directory / value).resolve()
    require(root.resolve() in path.parents, "Catalog path escapes the repository")
    if required:
        require(path.is_file(), "Missing file: " + str(path))
    return path


def load_catalog(root):
    records = []
    for path in sorted((root / "records").glob("*/manifest.json")):
        record = json.loads(path.read_text())
        record["directory"] = path.parent.relative_to(root).as_posix()
        record["date"] = timestamp(record["recorded_at"])
        record_id = record["id"]
        require(re.fullmatch(r"R\d{3,}", record_id or ""), "Invalid record ID")
        require(path.parent.name == record_id or path.parent.name.startswith(record_id + "-"), "Record folder/ID mismatch")
        require(record["schema_version"] == 1, "Unsupported record schema")
        require(all(isinstance(record.get(key), str) and record[key].strip() for key in ["title", "author"]), "Record title and author are required")
        require(record["category"] == CATEGORY, "Mixed categories cannot share this chart")
        require(record["timing"]["metric"] == METRIC, "Mixed timing metrics cannot share this chart")
        frames = record["timing"]["frames"]
        require(type(frames) is int and frames > 0, "Measured/published timing.frames must be positive")
        require(record["publication_status"] in {"published", "not_submitted", "submitted", "accepted", "rejected", "withdrawn"}, "Unknown publication status")
        relative_file(root, path.parent, "README.md")
        relative_file(root, path.parent, record["validation"]["report"])
        artifacts_path = relative_file(root, path.parent, "artifacts.json")
        artifacts = json.loads(artifacts_path.read_text())
        require(artifacts["schema_version"] == 1 and isinstance(artifacts["items"], list), "Invalid artifact catalog")
        movie = record["movie"]
        require(re.fullmatch(r"[0-9a-f]{64}", movie["sha256"] or ""), "Movie SHA-256 is required")
        require(type(movie["input_frames"]) is int and movie["input_frames"] > 0, "Movie input count is required")
        movie_path = relative_file(root, path.parent, movie["path"], required=record_id != "R000")
        if movie_path.exists():
            data = movie_path.read_bytes()
            require(hashlib.sha256(data).hexdigest() == movie["sha256"], "Movie checksum mismatch: " + record_id)
            require(sum(line.startswith(b"|") for line in data.splitlines()) == movie["input_frames"], "FM2 input count mismatch: " + record_id)
        if record_id == "R000":
            require(record["verification_status"] == "reference" and record["parent_record"] is None, "R000 must be the reference root")
        else:
            require(record["verification_status"] == "verified", "Only verified improvements belong in records/: " + record_id)
            require(movie_path.parent == path.parent.resolve() and movie_path.name == "movie.fm2", "Promoted inputs must be bundled as movie.fm2")
            require(record["validation"]["full_replay"] is True and record["validation"]["timing_verified"] is True, "Promotion requires full replay and timing verification")
            require(record["timing"]["calibration"]["status"] == "verified", "Promotion requires calibrated timing")
            relative_file(root, path.parent, record["timing"]["calibration"]["report"])
            require(isinstance(record["timing"]["finish_event"], str) and record["timing"]["finish_event"].strip(), "Finish event must be defined")
            require(record["experiment_ids"], "Promotion must name its experiments")
            toolchain = record["toolchain"]
            require(re.fullmatch(r"[0-9a-f]{40}", toolchain["source_commit"] or ""), "Pin the full search/tooling commit SHA")
            require(toolchain["emulator_version"] and toolchain["settings"], "Pin emulator version and settings")
            for name in ["emulator_sha256", "rom_sha256"]:
                require(re.fullmatch(r"[0-9a-f]{64}", toolchain[name] or ""), "Missing toolchain checksum: " + name)
        records.append(record)

    records.sort(key=lambda r: (r["date"], int(r["id"][1:])))
    require(records and records[0]["id"] == "R000", "The catalog must start with R000")
    seen = {}
    best = None
    for record in records:
        require(record["id"] not in seen, "Duplicate record ID")
        if best is not None:
            require(record["parent_record"] in seen, "Parent must precede the record")
            require(record["timing"]["frames"] < best, "A promoted record must improve the current project best")
        best = record["timing"]["frames"]
        seen[record["id"]] = record

    experiments = []
    experiment_ids = set()
    for path in sorted((root / "experiments").glob("*/experiment.json")):
        experiment = json.loads(path.read_text())
        experiment_id = experiment["id"]
        require(re.fullmatch(r"E\d{3,}", experiment_id or ""), "Invalid experiment ID")
        require(experiment_id not in experiment_ids, "Duplicate experiment ID")
        require(path.parent.name == experiment_id or path.parent.name.startswith(experiment_id + "-"), "Experiment folder/ID mismatch")
        require(experiment["schema_version"] == 1, "Unsupported experiment schema")
        require(experiment["status"] in EXPERIMENT_STATUSES, "Unknown experiment status")
        require(experiment["baseline_record"] in seen, "Unknown experiment baseline")
        require(experiment["title"] and experiment["summary"], "Experiment title and summary are required")
        timestamp(experiment["created_at"])
        relative_file(root, path.parent, "README.md")
        for record_id in experiment["record_ids"]:
            require(record_id in seen, "Experiment links an unknown record")
            require(experiment_id in seen[record_id]["experiment_ids"], "Experiment/record provenance disagrees")
        experiment["directory"] = path.parent.relative_to(root).as_posix()
        experiments.append(experiment)
        experiment_ids.add(experiment_id)
    for record in records:
        require(set(record["experiment_ids"]) <= experiment_ids, "Record links an unknown experiment")
        for experiment in experiments:
            if experiment["id"] in record["experiment_ids"]:
                require(record["id"] in experiment["record_ids"], "Experiment must link back to its promoted record")
    return records, experiments


def markdown(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def render_progress(records, experiments):
    baseline, best = records[0], records[-1]
    saved = baseline["timing"]["frames"] - best["timing"]["frames"]
    lines = [
        "# TAS research progress", "",
        "<!-- Generated by scripts/update_progress.py; edit catalog metadata instead. -->", "",
        f"**Current benchmark:** [{best['id']}]({best['directory']}/README.md) — **{best['timing']['frames']:,} TAS frames**, **{saved} frames saved** versus R000.", "",
        "R000 is the published reference. Later entries are locally verified project bests; publication status is tracked separately.", "",
        "![TAS improvement history](docs/assets/tas-history.svg)", "",
        "## Records", "",
        "| Record | Checkpoint date | Parent | TAS frames | Saved vs parent | Saved vs R000 | Verification / publication |",
        "| --- | --- | --- | ---: | ---: | ---: | --- |",
    ]
    by_id = {r["id"]: r for r in records}
    for record in records:
        frames = record["timing"]["frames"]
        parent = record["parent_record"]
        delta = by_id[parent]["timing"]["frames"] - frames if parent else 0
        lines.append(f"| [{record['id']}]({record['directory']}/README.md) | {record['date'].date()} | {parent or '—'} | {frames:,} | {delta} | {baseline['timing']['frames'] - frames} | {record['verification_status']} / {record['publication_status']} |")
    lines += ["", "## Experiments", "", "| Experiment | Status | Baseline | Findings / next step |", "| --- | --- | --- | --- |"]
    for experiment in experiments:
        lines.append(f"| [{experiment['id']}: {markdown(experiment['title'])}]({experiment['directory']}/README.md) | {experiment['status']} | {experiment['baseline_record']} | {markdown(experiment['summary'])} |")
    if not experiments:
        lines.append("| — | — | — | No experiments cataloged yet. |")
    lines += ["", "See [the workflow](docs/WORKFLOW.md) for experiment setup, promotion, and commit conventions.", "Regenerate with `python3 scripts/update_progress.py`; verify with `python3 scripts/update_progress.py --check`.", ""]
    return "\n".join(lines)


def render_graph(records):
    baseline = records[0]["timing"]["frames"]
    savings = [baseline - r["timing"]["frames"] for r in records]
    times = [r["date"].timestamp() for r in records]
    maximum = max(1, max(savings))
    left, right, top, bottom = 90, 930, 112, 272
    def x(i):
        return (left + right) / 2 if times[-1] == times[0] else left + (times[i] - times[0]) / (times[-1] - times[0]) * (right - left)
    def y(value):
        return bottom - value / maximum * (bottom - top)
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="360" viewBox="0 0 1000 360" role="img" aria-labelledby="title description">',
        '<title id="title">TAS improvement history</title>',
        f'<desc id="description">Frames saved against the published {baseline:,}-frame baseline. {len(records) - 1} verified project improvements. Dates are project adoption or promotion dates.</desc>',
        '<rect x="1" y="1" width="998" height="358" rx="12" fill="#ffffff" stroke="#d0d7de"/>',
        '<g font-family="system-ui, sans-serif" fill="#24292f">',
        '<text x="28" y="38" font-size="22" font-weight="700">TAS improvement history</text>',
        f'<text x="28" y="62" font-size="14" fill="#57606a">Frames saved versus R000 · {baseline:,} published TAS frames · higher is better</text>',
    ]
    ticks = sorted({round(maximum * i / 4) for i in range(5)})
    for tick in ticks:
        yy = y(tick)
        svg += [f'<line x1="{left}" y1="{yy:.1f}" x2="{right}" y2="{yy:.1f}" stroke="#eaeef2"/>', f'<text x="74" y="{yy + 5:.1f}" font-size="13" text-anchor="end">{tick}</text>']
    svg.append(f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" stroke="#8c959f"/>')
    if len(records) > 1:
        path = f"M {x(0):.1f} {y(savings[0]):.1f}"
        for i in range(1, len(records)):
            path += f" H {x(i):.1f} V {y(savings[i]):.1f}"
        svg.append(f'<path d="{path}" fill="none" stroke="#0969da" stroke-width="3"/>')
    label_indices = {0, len(records) - 1} if len(records) > 6 else set(range(len(records)))
    for i, record in enumerate(records):
        xx, yy = x(i), y(savings[i])
        description = f"{record['id']} · {record['recorded_at']} · {record['timing']['frames']:,} frames · {savings[i]} saved"
        svg.append(f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="6" fill="{"#57606a" if i == 0 else "#0969da"}"><title>{escape(description)}</title></circle>')
        if i in label_indices:
            anchor = "start" if i == 0 and len(records) > 1 else "end" if i == len(records) - 1 and len(records) > 1 else "middle"
            svg.append(f'<text x="{xx:.1f}" y="{yy - 14:.1f}" font-size="13" font-weight="600" text-anchor="{anchor}">{record["id"]} · {record["timing"]["frames"]:,} frames</text>')
    dates_drawn = set()
    for i in sorted({round((len(records) - 1) * n / 4) for n in range(5)}):
        date = str(records[i]["date"].date())
        if date not in dates_drawn:
            svg.append(f'<text x="{x(i):.1f}" y="298" font-size="12" text-anchor="middle">{date}</text>')
            dates_drawn.add(date)
    if len(records) == 1:
        svg.append('<text x="510" y="173" font-size="15" text-anchor="middle" fill="#57606a">No verified project improvement yet</text>')
    svg += ['<text x="510" y="328" font-size="12" text-anchor="middle" fill="#57606a">Project checkpoint date (UTC) · R000 is the adopted reference, not a new discovery</text>', '</g>', '</svg>', '']
    return "\n".join(svg)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--check", action="store_true", help="Fail on invalid metadata or stale generated files; do not write")
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        records, experiments = load_catalog(root)
        outputs = {root / "PROGRESS.md": render_progress(records, experiments), root / "docs/assets/tas-history.svg": render_graph(records)}
        stale = [str(path.relative_to(root)) for path, text in outputs.items() if not path.exists() or path.read_text() != text]
        if args.check:
            require(not stale, "Generated files are stale: " + ", ".join(stale))
            print("Catalog and generated files are current.")
        else:
            for path, text in outputs.items():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
            print(f"Generated progress and graph from {len(records)} record(s), {len(experiments)} experiment(s).")
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(1, f"Catalog error: {exc}\n")


if __name__ == "__main__":
    main()
