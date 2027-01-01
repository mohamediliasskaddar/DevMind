"""Cross-check the curated evidence without a running server or model downloads."""

from pathlib import Path
import hashlib
import json

import yaml

root = Path(__file__).resolve().parents[1]
folder = root / "docs/evidence"


def read(name):
    return json.loads((folder / (name + ".json")).read_text(encoding="utf8"))


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def check_checkpoints():
    checkpoints = json.loads((root / "handoff/provenance.json").read_text())["checkpoints"]
    registry = yaml.safe_load((root / "handoff/models.yaml").read_text(encoding="utf8"))
    for role, step in {"t1": 75, "t2": 75, "t3": 75, "t4": 50}.items():
        released = registry["adapters"][role]
        prefix = f"adapters/{role}_run/checkpoint-"
        selected = checkpoints[f"{prefix}{step}/trainer_state.json"]
        last = checkpoints[f"{prefix}{selected['max_steps']}/trainer_state.json"]
        assert selected["weight_sha256"] == released["sha256"]
        assert selected["adapter"]["base_model_name_or_path"] == released["base_model"]
        for key in ("r", "lora_alpha"):
            assert selected["adapter"][key] == released[key]
        assert selected["eval_loss"][-1]["loss"] < last["eval_loss"][-1]["loss"]
    rows = (root / "evaluation/results/team.jsonl").read_text(encoding="utf8").splitlines()
    team = [row for row in map(json.loads, rows) if row["variant"] == "t2_ft"]
    assert len(team) == 4
    assert all(row["sha256"] == registry["adapters"]["t2"]["sha256"] for row in team)
    return registry["adapters"]["t2"]["sha256"]


def check_decision():
    d = read("decision")
    a, b = d["before"], d["after"]
    assert a["run_state"] == "approval_required" and a["approval_required"]
    assert b["run_state"] == "cancelled" and b["finished_at"] and not b["approval_required"]
    assert b["deployment"] is None and d["replay_http"] == 409 and d["trace_identical"]
    assert b["audit"]["event_count"] == a["audit"]["event_count"] + 1
    assert d["events"][-1] == ["release.preview", "decided", "rejected"]
    assert len(d["step_usage"]) == 6
    for call in d["step_usage"]:
        assert call["telemetry"]["mock"] is False
        (step,) = [s for s in d["trace"] if s["agent"] == call["agent"]]
        assert step["run_id"] == d["run_id"]
        attempts = [c for c in d["step_usage"] if c["agent"] == call["agent"]]
        for key in ("prompt_tokens", "completion_tokens", "latency_ms"):
            assert step[key] == sum(c[key] for c in attempts)


def check_individual(revision, t2):
    data = read("individual")
    roles = data["roles"]
    core = {"code_analysis", "review", "test_generation", "quality"}
    links = {
        "code_analysis": set(),
        "review": {"code_analysis"},
        "test_generation": {"code_analysis", "review"},
        "debug": {"test_generation"},
        "quality": {"code_analysis", "test_generation"},
        "documentation": core,
        "devops": core,
    }
    assert not data["errors"] and set(roles) == set(links)
    assert len({r["run_id"] for r in roles.values()}) == 7
    for role, r in roles.items():
        assert not r["errors"] and r["status"] == "completed"
        assert r["revision"] == revision and r["audit"]["event_count"] > 0
        assert len(bytes.fromhex(r["export_sha256"])) == 32
        assert r["source_run_ids"] == {k: roles[k]["run_id"] for k in links[role]}
        for k in links[role]:
            assert r["inputs"][k] == roles[k]["section_sha256"]
        assert bool(r["calls"]) == (role != "quality")
        for call in r["calls"]:
            assert call["telemetry"]["mock"] is False and call["dataset"] == revision
    tests, debug, quality = roles["test_generation"], roles["debug"], roles["quality"]
    assert tests["calls"][0]["telemetry"]["adapter_sha256"] == t2
    assert tests["model_submitted"] and tests["after"]["status"] == "fail"
    assert debug["contract_rerun"]["passed"] == 8
    assert debug["contract_rerun"]["status"] == "pass"
    if tests["after"]["collection_errors"]:
        assert not tests["model_executed"] and tests["contract_original"]["failed"] == 1
        assert debug["rerun"]["collection_errors"] > 0
    assert quality["inputs"]["semgrep"] == roles["code_analysis"]["scan_sha256"]
    assert quality["gate"]["semgrep_available"]
    assert roles["devops"]["gate"] == quality["gate"]["status"] == "fail"


def check_install_and_archive():
    from evaluation.check_kaggle import DIGEST

    artifact = read("kaggle")
    assert artifact["version"] == 3 and artifact["source_sha256"] == DIGEST
    archive = json.loads((root / "handoff/provenance.json").read_bytes())["evaluations"]
    slices = artifact["slices"]
    assert len(slices) == 6 and sum(s["rows"] for s in slices.values()) == 200
    for name, entry in slices.items():
        original = archive["kaggle-v3/" + name]
        assert entry["rows"] == original["n"]
        assert entry["sha256"] == original["sha256"]
        if name.startswith("eval_t3"):
            assert entry["rescored_cause_correct"] == original["cause_ok"]["positive"]
    install = read("clean-install")
    assert not install["errors"] and install["semgrep_available"]
    assert install["status"] == "completed" and install["revision"] == read("workflow")["revision"]
    (call,) = install["step_usage"]
    assert call["telemetry"]["mock"] is False and call["http"] == 200
    (step,) = [row for row in install["trace"] if row["agent"] == "code_analysis"]
    assert step["run_id"] == install["run_id"]
    for key in ("latency_ms", "prompt_tokens", "completion_tokens"):
        assert step[key] == call[key] and step[key] > 0


def check_presentation():
    demo = root / "docs/demo"
    assert digest(demo / "DevMind-silent.mp4") == (
        "538c62028d86f5f77c5e3849ff7c4cb37339169cc20afc80622736a27c071a97"
    )
    assert (demo / "lecture-fr.pdf").read_bytes().startswith(b"%PDF")
    script = (demo / "lecture-fr.md").read_text(encoding="utf8")
    rows = json.loads((demo / "silent-scenes.json").read_bytes())
    assert len(rows) == 35
    elapsed = 0
    for scene in rows:
        assert scene["duration"] > 0
        start = f"{elapsed // 60:02}:{elapsed % 60:02}"
        elapsed += scene["duration"]
        stop = f"{elapsed // 60:02}:{elapsed % 60:02}"
        assert f"{start} – {stop} · {scene['title']}" in script and scene["voice"] in script
    assert elapsed == 297
    run = read("silent")
    assert not run["deployment"]["published"] and run["deployment"]["status"] == "pass"
    assert run["gate"]["status"] == "fail"
    assert all(not capture["errors"] for capture in run["browser"].values())
    export = folder / "silent-export.md"
    assert digest(export) == run["export_sha256"]
    text = export.read_text(encoding="utf8")
    assert run["run_id"] in text and run["revision"] in text
    assert len(run["step_usage"]) == 6
    for c in run["step_usage"]:
        assert c["telemetry"]["mock"] is False and c["http"] == 200
        assert c["input_sha256"] in text
    for key, counts in {"existing": (1, 0), "combined": (10, 1), "repaired": (11, 0)}.items():
        result = run["tests"][key]
        assert (result["passed"], result["failed"]) == counts
        assert result["stdout"].count(" PASSED") == counts[0]
        assert result["stdout"].count(" FAILED") == counts[1]
        assert result["exit_code"] == counts[1]
    assert all(job["conclusion"] == "success" for job in run["ci"]["jobs"])


def check_folder_demo():
    demo = root / "docs/demo"
    run = read("demo-5min")
    media = run["media"]
    assert digest(demo / "DevMind-5min.mp4") == media["sha256"]
    assert media["seconds"] == 300 and media["frames"] == 7500
    assert media["fps"] == 25 and media["audio_streams"] == 1
    assert media["audio_codec"] == "aac" and media["audio_language"] == "fra"
    assert media["audio_sample_rate_hz"] == 24000
    assert (demo / "lecture-fr-5min.pdf").read_bytes().startswith(b"%PDF")
    script = (demo / "lecture-fr-5min.md").read_text(encoding="utf8")
    rows = json.loads((demo / "scenes-5min.json").read_bytes())
    elapsed = 0
    for row in rows:
        start = f"{elapsed // 60:02}:{elapsed % 60:02}"
        assert row["start_time"] == start and row["duration"] > 0
        elapsed += row["duration"]
        stop = f"{elapsed // 60:02}:{elapsed % 60:02}"
        assert f"{start} – {stop} · {row['title']}" in script and row["voice"] in script
    assert len(rows) == 37 and elapsed == media["seconds"]
    export = folder / "demo-5min-export.md"
    assert digest(export) == run["export_sha256"]
    assert run["run_id"] in export.read_text(encoding="utf8")
    assert run["source"] == "local folder" and len(run["paths"]) == 4
    assert run["browser"]["windows"]["confirmed_files"] == len(run["paths"])
    assert not any(run["browser"][k]["errors"] for k in ("launch", "inspect", "monitor"))
    assert len(run["solo"]["step_usage"]) == 1 and run["solo"]["result"]["key"] == "t1"
    assert len(run["step_usage"]) == 6
    for step in run["solo"]["step_usage"] + run["step_usage"]:
        assert step["http"] == 200 and step["telemetry"]["mock"] is False
        assert step["dataset"] == run["revision"]
    assert run["gate"]["status"] == "fail" and not run["deployment"]["published"]
    assert run["deployment"]["status"] == "pass"
    tests = run["tests"]
    assert tests["combined"]["collection_errors"] == 1
    assert "ModuleNotFoundError" in tests["combined"]["stdout"]
    for key, counts in {"existing": (1, 1), "adapted_tests": (6, 2), "adapted_repair": (8, 0)}.items():
        sample = tests[key]
        assert (sample["passed"], sample["failed"]) == counts
        assert sample["stdout"].count(" PASSED") == counts[0]
        assert sample["stdout"].count(" FAILED") == counts[1]


def main():
    check_folder_demo()
    check_presentation()
    check_install_and_archive()
    full = read("workflow")
    check_decision()
    check_individual(full["revision"], check_checkpoints())
    assert full["status"] == "completed" and not full["errors"]
    assert full["deployment"]["published"] is False and full["deployment"]["status"] == "pass"
    assert full["quality_gate"]["status"] == "fail"
    assert full["fixes"]["applied_to_host"] is False
    assert full["fixes"]["triage"]["needs_human"] is True
    assert full["tests"]["model_executed"] and full["tests"]["before"]["coverage"] == 17.65
    assert full["tests"]["after"]["failed"] == 1 and full["tests"]["after"]["coverage"] == 100
    assert full["fixes"]["rerun"]["passed"] == 11 and full["fixes"]["rerun"]["failed"] == 0
    assert (
        len(full["step_usage"]) == 6 and len(full["audit"]) == full["audit_summary"]["event_count"]
    )
    assert digest(folder / "export.md") == full["approval_export_sha256"]
    export = (folder / "export.md").read_text(encoding="utf8")
    assert full["run_id"] in export and full["revision"] in export
    analysis = json.loads(export.split("## Analysis\n", 1)[1].split("\n## ", 1)[0])
    paths = json.loads(export.split("## Paths\n", 1)[1].split("\n## ", 1)[0])
    assert set(paths) == set(full["paths"])
    claims = set(analysis["architecture"]["entry_points"])
    assert len(claims) == 5
    assert claims.difference(paths) == {"postage.py", "checkout.py", "application.py"}
    for call in full["step_usage"]:
        assert call["input_sha256"] in export and call["telemetry"]["mock"] is False
    for step in full["trace"]:
        calls = [c for c in full["step_usage"] if c["agent"] == step["agent"]]
        if calls:
            for key in ("latency_ms", "prompt_tokens", "completion_tokens"):
                assert step[key] == sum(c[key] for c in calls)
    assert read("review")["source_run_ids"]["code_analysis"] == read("analysis")["run_id"]
    assert read("review")["revision"] == read("analysis")["revision"] == full["revision"]
    assert read("rejection")["run_state"] == "cancelled"
    assert read("repository")["semgrep"]["available"]
    assert read("repository")["revision"] == read("repository-offline")["revision"]
    assert (
        read("repository")["status"] == "completed"
        and read("repository-offline")["status"] == "partial"
    )
    assert {s["gate"] for s in read("ci").values()} == {"pass", "fail", "unavailable"}
    assert all(not r["errors"] for r in read("browser").values())
    assert (
        digest(root / "docs/demo/DevMind.mp4")
        == "b7f97b330051003b77aff772869ea1f513232dbccef39c731cc4d885ca12e99d"
    )
    assert json.loads((root / "frontend/public/study.json").read_text()) == json.loads(
        (root / "evaluation/results/summary.json").read_text()
    )
    print(
        "Verified checkpoint identity, fixture, traces, decision, handoffs, export, gates, browser, video digest and dashboard"
    )


if __name__ == "__main__":
    main()
