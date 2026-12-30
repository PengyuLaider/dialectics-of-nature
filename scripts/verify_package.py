# -*- coding: utf-8 -*-
"""Comprehensive automated validation suite for dialectics-of-nature Skill (v1.1.0)."""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
DB_DIR = SKILL_ROOT / "database"
SCRIPTS_DIR = SKILL_ROOT / "scripts"
ASSETS_DIR = SKILL_ROOT / "assets"
TESTS_DIR = SKILL_ROOT / "tests"
TESTS_DIR.mkdir(parents=True, exist_ok=True)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run_cli(*args):
    proc = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "knowledge.py")] + list(args),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if proc.returncode != 0:
        raise AssertionError("CLI failed ({}): {}".format(" ".join(args), proc.stderr or proc.stdout))
    return proc.stdout


def main():
    report = {"checks": {}, "passed": True}

    # 1. Manifest & SHA-256 parity
    manifest = json.loads((DB_DIR / "manifest.json").read_text(encoding="utf-8-sig"))
    for fname, expected in manifest["sha256"].items():
        actual = sha256_file(DB_DIR / fname)
        assert actual == expected, "SHA256 mismatch for {}".format(fname)
    report["checks"]["manifest_sha256"] = "OK ({} files)".format(len(manifest["sha256"]))

    # 2. Relational, 54/54 TOC subsection coverage & SQLite parity
    cur = json.loads((DB_DIR / "curriculum.json").read_text(encoding="utf-8-sig"))
    knowledge = json.loads((DB_DIR / "knowledge.json").read_text(encoding="utf-8-sig"))
    terms = json.loads((DB_DIR / "terms.json").read_text(encoding="utf-8-sig"))
    corrs = json.loads((DB_DIR / "corrections.json").read_text(encoding="utf-8-sig"))
    quotes = json.loads((DB_DIR / "quotes.json").read_text(encoding="utf-8-sig"))
    cmps = json.loads((DB_DIR / "comparisons.json").read_text(encoding="utf-8-sig"))
    qs = json.loads((DB_DIR / "question_bank.json").read_text(encoding="utf-8-sig"))
    bp = json.loads((DB_DIR / "blueprints.json").read_text(encoding="utf-8-sig"))
    tcs = json.loads((DB_DIR / "teaching_cases.json").read_text(encoding="utf-8-sig"))
    iqs = json.loads((DB_DIR / "interview_qa.json").read_text(encoding="utf-8-sig"))

    k_ids = {k["id"] for k in knowledge}
    assert len(k_ids) == len(knowledge)

    # Assert 100% direct coverage of all 54 TOC subsections
    kn_subs = {k["subsection"] for k in knowledge}
    toc_subs = []
    for ch in cur["chapters"]:
        for s in ch["sections"]:
            subs = s.get("subsections") or [{"id": s["id"]}]
            for sub in subs:
                toc_subs.append(sub["id"])
    missing_subs = [sid for sid in toc_subs if sid not in kn_subs]
    assert not missing_subs, "Uncovered TOC subsections: {}".format(missing_subs)

    for r in cur["routes"]:
        for kid in r["ids"]:
            assert kid in k_ids, "Missing route knowledge {}".format(kid)
    for item in terms + corrs + quotes + cmps:
        for kid in item["related_knowledge"]:
            assert kid in k_ids, "Missing related_knowledge {}".format(kid)
    for item in qs + tcs:
        for kid in item["knowledge"]:
            assert kid in k_ids, "Missing knowledge link {}".format(kid)
    for iq in iqs:
        for kid in iq["cross_link"]:
            assert kid in k_ids, "Missing cross_link {}".format(kid)

    # Zero-overlap & exact 100 pts across 3 mock papers
    q_by_id = {q["id"]: q for q in qs}
    used_qids = set()
    for pname, p in bp["model_papers"].items():
        pts = 0
        for sec in p["sections"]:
            for qid in sec["question_ids"]:
                assert qid not in used_qids, "Duplicate question across model papers: {}".format(qid)
                used_qids.add(qid)
                q = q_by_id[qid]
                assert abs(sum(q["marking"]) - q["points"]) < 1e-6
                pts += q["points"]
        assert pts == 100, "{} points={} != 100".format(pname, pts)

    conn = sqlite3.connect(str(DB_DIR / "knowledge.sqlite3"))
    counts = {
        "chapters": len(cur["chapters"]),
        "routes": len(cur["routes"]),
        "knowledge": len(knowledge),
        "terms": len(terms),
        "corrections": len(corrs),
        "quotes": len(quotes),
        "comparisons": len(cmps),
        "questions": len(qs),
        "teaching_cases": len(tcs),
        "interview_qa": len(iqs),
    }
    for tbl, expected_cnt in counts.items():
        actual_cnt = conn.execute("SELECT COUNT(*) FROM " + tbl).fetchone()[0]
        assert actual_cnt == expected_cnt, "SQLite {} count {} != {}".format(tbl, actual_cnt, expected_cnt)
    conn.close()
    report["checks"]["toc_coverage_and_sqlite"] = "OK (54/54 TOC subsections covered; {})".format(counts)

    # 3. CLI subcommand smoke tests (32 commands)
    assert json.loads(run_cli("outline"))[0]["chapter"] == 0
    assert json.loads(run_cli("outline", "--chapter", "1"))["chapter"] == 1
    assert json.loads(run_cli("section", "4.3"))["chapter"] == 4
    assert json.loads(run_cli("search", "科学例外论"))["count"] >= 1
    assert json.loads(run_cli("search", "战略性思维", "--chapter", "3"))["count"] >= 1
    assert json.loads(run_cli("get", "K01-010"))["id"] == "K01-010"
    assert json.loads(run_cli("get", "QT46"))["id"] == "QT46"
    assert json.loads(run_cli("get", "CMP03"))["id"] == "CMP03"
    assert "answer_steps" not in json.loads(run_cli("get", "Q015", "--student"))
    assert len(json.loads(run_cli("get", "Q015", "--with-knowledge"))["principles"]) >= 1
    assert json.loads(run_cli("get", "Q015", "--grade", "8", "9"))["total_got"] == 17.0
    assert json.loads(run_cli("terms", "人工自然界"))["count"] >= 1
    assert json.loads(run_cli("terms", "--chapter", "4", "--student", "--limit", "5"))["count"] == 5
    assert json.loads(run_cli("corrections", "反科学主义"))["count"] >= 1
    assert json.loads(run_cli("quotes", "诚实代理人"))["count"] >= 1
    assert json.loads(run_cli("compare", "法兰克福"))["count"] >= 1
    rev = json.loads(run_cli("review", "--chapter", "1", "--section", "1.2", "--student"))
    assert rev["count"] >= 1 and "statement" not in rev["items"][0]
    assert json.loads(run_cli("drill", "--chapter", "5", "--action", "知识抽背", "--level", "必背", "--student", "--limit", "3"))["count"] == 3
    assert json.loads(run_cli("drill", "--chapter", "4", "--action", "概念默写", "--student", "--limit", "4"))["count"] == 4
    assert json.loads(run_cli("drill", "--chapter", "2", "--action", "辨析纠错", "--student", "--limit", "3"))["count"] == 3
    assert json.loads(run_cli("drill", "--chapter", "5", "--action", "思考题", "--student", "--limit", "4"))["count"] == 4
    assert json.loads(run_cli("drill", "--chapter", "2", "--action", "讨论专题", "--student", "--limit", "4"))["count"] == 4
    assert json.loads(run_cli("drill", "--chapter", "3", "--action", "口试演练", "--student", "--limit", "3"))["count"] == 3
    assert len(json.loads(run_cli("routes"))) == 8
    assert json.loads(run_cli("routes", "R01"))["id"] == "R01"
    assert json.loads(run_cli("teaching", "观察渗透理论", "--view", "答疑"))["count"] >= 1
    assert json.loads(run_cli("teaching", "TC14", "--view", "评分"))["count"] == 1
    assert json.loads(run_cli("questions", "--use", "textbook_reflection", "--limit", "30"))["count"] == 22
    assert json.loads(run_cli("questions", "--use", "practice", "--limit", "30"))["count"] == 12
    assert json.loads(run_cli("blueprint", "--chapter", "3", "--difficulty", "提高"))["chapter_blueprints"][0]["chapter"] == 3
    assert json.loads(run_cli("methods", "M09"))["count"] == 1
    assert json.loads(run_cli("interview", "--lang", "zh", "--student", "--limit", "4"))["count"] == 4
    assert json.loads(run_cli("interview", "--lang", "en", "--student", "--limit", "4"))["count"] == 4
    assert json.loads(run_cli("stats"))["knowledge_count"] == len(knowledge)
    report["checks"]["cli_subcommands"] = "OK (34 commands verified)"

    # 4. Representative regression cases (12 cases)
    rep_cases = json.loads((TESTS_DIR / "representative_cases.json").read_text(encoding="utf-8-sig"))
    for rc in rep_cases:
        out = json.loads(run_cli(*rc["cli"]))
        # Extract all IDs returned in the top-level list field
        found_ids = set()
        for key in ("results", "corrections", "comparisons", "terms", "quotes", "cases", "items", "questions"):
            if key in out and isinstance(out[key], list):
                for entry in out[key]:
                    if isinstance(entry, dict) and "id" in entry:
                        found_ids.add(entry["id"])
        for eid in rc["expected_ids"]:
            assert eid in found_ids, "Representative case {} missed expected id {} (got {})".format(rc["id"], eid, found_ids)
    report["checks"]["representative_cases"] = "OK ({} cases passed)".format(len(rep_cases))

    # 5. Mock paper export + handbook export + Word pair check
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for pname in ("闭卷期末A", "开卷论析B", "专题冲刺C"):
            data_json = run_cli("exam-paper", "--paper", pname, "--view", "数据")
            jp = tmp_dir / (pname + ".json")
            jp.write_text(data_json, encoding="utf-8")
            chk = json.loads(run_cli("paper-check", str(jp), "--require-answers"))
            assert chk["passed"] and chk["computed_points"] == 100
            md = run_cli("student-paper", str(jp))
            assert "100 分" in md
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "export_exam.py"), "--paper", pname, "--out-dir", str(tmp_dir)],
                capture_output=True, text=True, encoding="utf-8",
            )
            assert proc.returncode == 0, proc.stderr or proc.stdout
            exp = json.loads(proc.stdout)
            assert exp["pair_check"]["passed"] and exp["pair_check"]["total_points"] == 100

        for hmode in ("full", "compact"):
            hp = tmp_dir / ("handbook_{}.docx".format(hmode))
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "export_handbook.py"), "--mode", hmode, "--out", str(hp)],
                capture_output=True, text=True, encoding="utf-8",
            )
            assert proc.returncode == 0, proc.stderr or proc.stdout
            hres = json.loads(proc.stdout)
            assert hres["tables"] >= 12 and hres["bytes"] > 15000
    report["checks"]["word_exports"] = "OK (3 mock papers + pair check + full/compact handbooks passed)"

    # 6. Visual assets check (6 diagrams + 2 responsive covers)
    expected_figs = [
        ASSETS_DIR / "fig01-nature-evolution.png",
        ASSETS_DIR / "fig02-scitech-structure.png",
        ASSETS_DIR / "fig03-methodology-matrix.png",
        ASSETS_DIR / "fig04-sts-governance.png",
        ASSETS_DIR / "fig05-china-scitech-timeline.png",
        ASSETS_DIR / "fig06-system-overview.png",
        SKILL_ROOT / "docs" / "assets" / "cover.jpg",
        SKILL_ROOT / "docs" / "assets" / "cover-compact.jpg",
    ]
    for fp in expected_figs:
        assert fp.is_file() and fp.stat().st_size > 20000, "Missing or corrupt visual asset: {}".format(fp.name)
    report["checks"]["visual_assets"] = "OK (6 academic PNG diagrams + 2 responsive JPG covers)"

    # 7. Reference link check & privacy scan
    local_path_re = re.compile(
        r"(?i)(?:(?<![a-z0-9])[a-z]:[/\\]+|" + "/" + "(?:Users|home)/|" + "file" + ":///)"
    )
    email_re = re.compile(r"(?i)[a-z0-9_.+%\-]+@[a-z0-9.\-]+\.[a-z]{2,}")
    privacy_hits = []
    link_re = re.compile(r"\[[^\]]+\]\(([^)#]+)")
    broken_links = []

    for path in SKILL_ROOT.rglob("*"):
        if not path.is_file():
            continue
        if "__pycache__" in path.parts or path.suffix in (".sqlite3", ".pyc", ".jpg", ".jpeg", ".png", ".webp"):
            continue
        txt = path.read_text(encoding="utf-8-sig")
        if local_path_re.search(txt):
            privacy_hits.append("local_path:" + str(path.relative_to(SKILL_ROOT)))
        for em in email_re.findall(txt):
            if not em.lower().endswith(("@users.noreply.github.com", "@example.com")):
                privacy_hits.append("email:" + str(path.relative_to(SKILL_ROOT)) + ":" + em)
        if path.suffix == ".md":
            for m in link_re.findall(txt):
                if m.startswith(("http://", "https://")) or m == "tests/validation_summary.json":
                    continue
                target = (path.parent / m).resolve()
                if not target.exists():
                    broken_links.append(str(path.relative_to(SKILL_ROOT)) + " -> " + m)

    assert not privacy_hits, "Privacy scan failed: {}".format(privacy_hits)
    assert not broken_links, "Broken markdown links: {}".format(broken_links)
    report["checks"]["privacy_and_links"] = "OK (zero local paths, zero emails, zero broken links)"

    report["version"] = manifest["version"]
    report["python_version"] = sys.version.split()[0]
    (TESTS_DIR / "validation_summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
