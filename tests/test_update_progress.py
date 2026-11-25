"""Catalog checks use synthetic fixtures, never game ROMs or real new records."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET


PROJECT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT / "scripts/update_progress.py"
SPEC = importlib.util.spec_from_file_location("update_progress", SCRIPT)
catalog = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(catalog)


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        source = PROJECT / "records/R000-happylee-baseline"
        target = self.root / "records/R000-happylee-baseline"
        shutil.copytree(source, target)
        self.baseline = json.loads((target / "manifest.json").read_text())

    def save_record(self, record):
        directory = self.root / "records" / record["id"]
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "manifest.json").write_text(json.dumps(record))
        return directory

    def add_record(self, record_id="R001", frames=17867, parent="R000"):
        """Create a structurally verified fixture; this is not emulation evidence."""
        record = copy.deepcopy(self.baseline)
        record.update({
            "id": record_id,
            "recorded_at": "2026-11-26" if record_id == "R001" else "2026-11-27",
            "parent_record": parent,
            "experiment_ids": ["E001"],
            "verification_status": "verified",
            "publication_status": "not_submitted",
            "title": "Synthetic catalog test",
        })
        movie = b"version 3\n|0|........|........||\n|0|.......A|........||\n"
        record["movie"] = {
            "path": "movie.fm2", "sha256": hashlib.sha256(movie).hexdigest(),
            "input_frames": 2,
        }
        record["timing"].update({
            "frames": frames,
            "finish_event": "Synthetic fixture event, not a game claim",
            "calibration": {"status": "verified", "report": "calibration.md"},
        })
        record["validation"] = {
            "full_replay": True, "timing_verified": True, "report": "validation.md",
        }
        directory = self.save_record(record)
        for name in ["README.md", "validation.md", "calibration.md"]:
            (directory / name).write_text("Synthetic test fixture only.\n")
        (directory / "movie.fm2").write_bytes(movie)
        (directory / "artifacts.json").write_text('{"schema_version":1,"items":[]}\n')
        experiment = self.root / "experiments/E001-test"
        experiment.mkdir(parents=True, exist_ok=True)
        (experiment / "README.md").write_text("Synthetic experiment.\n")
        path = experiment / "experiment.json"
        data = json.loads(path.read_text()) if path.exists() else {
            "schema_version": 1, "id": "E001", "title": "Synthetic test",
            "status": "promoted", "baseline_record": "R000",
            "created_at": "2026-11-25", "summary": "Fixture only", "record_ids": [],
        }
        data["record_ids"].append(record_id)
        path.write_text(json.dumps(data))
        return record

    def test_baseline_is_portable_without_ignored_download_and_has_one_point(self):
        self.assertFalse((self.root / "movies/reference").exists())
        records, experiments = catalog.load_catalog(self.root)
        self.assertEqual([record["id"] for record in records], ["R000"])
        self.assertEqual(experiments, [])
        graph = catalog.render_graph(records)
        xml = ET.fromstring(graph)
        self.assertEqual(len(xml.findall(".//{http://www.w3.org/2000/svg}circle")), 1)
        self.assertEqual(len(xml.findall(".//{http://www.w3.org/2000/svg}path")), 0)
        self.assertIn("0 verified project improvements", graph)
        self.assertIn("No verified project improvement yet", graph)

    def test_timing_score_is_not_inferred_from_input_file_length(self):
        self.add_record()
        records, experiments = catalog.load_catalog(self.root)
        self.assertEqual(records[-1]["movie"]["input_frames"], 2)
        self.assertEqual(records[-1]["timing"]["frames"], 17867)
        progress = catalog.render_progress(records, experiments)
        self.assertIn("**1 frames saved**", progress)
        self.assertIn("17,867", progress)
        self.assertNotIn("17,866 frames saved", progress)

    def test_rejects_drafts_or_incomplete_verification(self):
        original = self.add_record()
        cases = [
            ("draft", {"verification_status": "draft"}),
            ("no full replay", {"validation": {**original["validation"], "full_replay": False}}),
            ("no timing verification", {"validation": {**original["validation"], "timing_verified": False}}),
        ]
        for name, changes in cases:
            with self.subTest(name=name):
                record = copy.deepcopy(original)
                record.update(changes)
                self.save_record(record)
                with self.assertRaises(ValueError):
                    catalog.load_catalog(self.root)

    def test_rejects_pending_or_missing_calibration_evidence(self):
        original = self.add_record()
        for calibration in [
            {"status": "pending", "report": "calibration.md"},
            {"status": "verified", "report": "missing.md"},
        ]:
            with self.subTest(calibration=calibration):
                record = copy.deepcopy(original)
                record["timing"]["calibration"] = calibration
                self.save_record(record)
                with self.assertRaises(ValueError):
                    catalog.load_catalog(self.root)

    def test_promotion_must_beat_current_best_not_only_its_parent(self):
        self.add_record("R001", frames=17860)
        self.add_record("R002", frames=17865, parent="R000")
        with self.assertRaisesRegex(ValueError, "current project best"):
            catalog.load_catalog(self.root)

    def test_unknown_parent_is_rejected(self):
        self.add_record(parent="R999")
        with self.assertRaisesRegex(ValueError, "Parent must precede"):
            catalog.load_catalog(self.root)

    def test_movie_hash_and_input_count_are_both_checked(self):
        original = self.add_record()
        record = copy.deepcopy(original)
        record["movie"]["sha256"] = "0" * 64
        self.save_record(record)
        with self.assertRaisesRegex(ValueError, "checksum mismatch"):
            catalog.load_catalog(self.root)
        record = copy.deepcopy(original)
        record["movie"]["input_frames"] = 3
        self.save_record(record)
        with self.assertRaisesRegex(ValueError, "input count mismatch"):
            catalog.load_catalog(self.root)

    def test_check_reports_stale_outputs_without_rewriting_them(self):
        command = [sys.executable, str(SCRIPT), "--root", str(self.root)]
        subprocess.run(command, check=True, capture_output=True, text=True)
        current = subprocess.run(command + ["--check"], capture_output=True, text=True)
        self.assertEqual(current.returncode, 0, current.stderr)
        progress = self.root / "PROGRESS.md"
        progress.write_text("Deliberately stale index.\n")
        before = {p: p.read_bytes() for p in [progress, self.root / "docs/assets/tas-history.svg"]}
        stale = subprocess.run(command + ["--check"], capture_output=True, text=True)
        self.assertNotEqual(stale.returncode, 0)
        self.assertIn("stale", stale.stderr)
        self.assertEqual(before, {p: p.read_bytes() for p in before})


if __name__ == "__main__":
    unittest.main()
