# -*- coding: utf-8 -*-
"""Rebuild knowledge.sqlite3 and manifest.json from JSON sources (Python 3.7+ stdlib only)."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
DB_DIR = SKILL_ROOT / "database"
SQLITE_PATH = DB_DIR / "knowledge.sqlite3"
MANIFEST_PATH = DB_DIR / "manifest.json"

JSON_FILES = [
    "curriculum.json",
    "knowledge.json",
    "terms.json",
    "corrections.json",
    "quotes.json",
    "comparisons.json",
    "question_bank.json",
    "blueprints.json",
    "teaching_cases.json",
    "interview_qa.json",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(name: str):
    return json.loads((DB_DIR / name).read_text(encoding="utf-8-sig"))


def build_sqlite():
    curriculum = load_json("curriculum.json")
    knowledge = load_json("knowledge.json")
    terms = load_json("terms.json")
    corrections = load_json("corrections.json")
    quotes = load_json("quotes.json")
    comparisons = load_json("comparisons.json")
    questions = load_json("question_bank.json")
    blueprints = load_json("blueprints.json")
    teaching = load_json("teaching_cases.json")
    interview = load_json("interview_qa.json")

    if SQLITE_PATH.exists():
        SQLITE_PATH.unlink()

    conn = sqlite3.connect(str(SQLITE_PATH))
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE metadata (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );

        CREATE TABLE chapters (
            chapter INTEGER PRIMARY KEY,
            code TEXT NOT NULL,
            name TEXT NOT NULL,
            pages TEXT NOT NULL,
            summary TEXT NOT NULL,
            sections_json TEXT NOT NULL,
            reflection_questions_json TEXT NOT NULL
        );

        CREATE TABLE routes (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            reason TEXT NOT NULL,
            chapters_json TEXT NOT NULL,
            ids_json TEXT NOT NULL
        );

        CREATE TABLE knowledge (
            id TEXT PRIMARY KEY,
            chapter INTEGER NOT NULL,
            section TEXT NOT NULL,
            subsection TEXT NOT NULL,
            topic TEXT NOT NULL,
            type TEXT NOT NULL,
            level TEXT NOT NULL,
            title TEXT NOT NULL,
            book_pages TEXT NOT NULL,
            statement TEXT NOT NULL,
            key_points_json TEXT NOT NULL,
            quotes_json TEXT NOT NULL,
            conditions TEXT NOT NULL,
            pitfalls TEXT NOT NULL,
            keywords_json TEXT NOT NULL,
            review_prompt TEXT NOT NULL,
            follow_up TEXT NOT NULL
        );

        CREATE TABLE terms (
            id TEXT PRIMARY KEY,
            term TEXT NOT NULL,
            en_or_alias TEXT NOT NULL,
            chapter INTEGER NOT NULL,
            section TEXT NOT NULL,
            book_pages TEXT NOT NULL,
            category TEXT NOT NULL,
            definition TEXT NOT NULL,
            distinction TEXT NOT NULL,
            related_knowledge_json TEXT NOT NULL
        );

        CREATE TABLE corrections (
            id TEXT PRIMARY KEY,
            chapter INTEGER NOT NULL,
            section TEXT NOT NULL,
            title TEXT NOT NULL,
            misconception TEXT NOT NULL,
            correction TEXT NOT NULL,
            textbook_rule TEXT NOT NULL,
            related_knowledge_json TEXT NOT NULL
        );

        CREATE TABLE questions (
            id TEXT PRIMARY KEY,
            chapter INTEGER NOT NULL,
            section TEXT NOT NULL,
            title TEXT NOT NULL,
            kind TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            use TEXT NOT NULL,
            points REAL NOT NULL,
            prompt TEXT NOT NULL,
            answer_steps_json TEXT NOT NULL,
            marking_json TEXT NOT NULL,
            knowledge_json TEXT NOT NULL,
            book_pages TEXT NOT NULL,
            grading_notes TEXT NOT NULL
        );

        CREATE TABLE teaching_cases (
            id TEXT PRIMARY KEY,
            chapter INTEGER NOT NULL,
            section TEXT NOT NULL,
            topic TEXT NOT NULL,
            keywords_json TEXT NOT NULL,
            pages TEXT NOT NULL,
            prompt TEXT NOT NULL,
            student TEXT NOT NULL,
            first_error TEXT NOT NULL,
            reply TEXT NOT NULL,
            answer TEXT NOT NULL,
            rubric_json TEXT NOT NULL,
            equivalent TEXT NOT NULL,
            variation TEXT NOT NULL,
            knowledge_json TEXT NOT NULL
        );

        CREATE TABLE interview_qa (
            id TEXT PRIMARY KEY,
            lang TEXT NOT NULL,
            chapter INTEGER NOT NULL,
            topic TEXT NOT NULL,
            question TEXT NOT NULL,
            oral_answer TEXT NOT NULL,
            key_points_json TEXT NOT NULL,
            follow_ups_json TEXT NOT NULL,
            cross_link_json TEXT NOT NULL
        );

        CREATE TABLE quotes (
            id TEXT PRIMARY KEY,
            chapter INTEGER NOT NULL,
            book_pages TEXT NOT NULL,
            speaker TEXT NOT NULL,
            quote TEXT NOT NULL,
            source TEXT NOT NULL,
            exam_usage TEXT NOT NULL,
            related_knowledge_json TEXT NOT NULL
        );

        CREATE TABLE comparisons (
            id TEXT PRIMARY KEY,
            chapter INTEGER NOT NULL,
            title TEXT NOT NULL,
            book_pages TEXT NOT NULL,
            columns_json TEXT NOT NULL,
            rows_json TEXT NOT NULL,
            takeaway TEXT NOT NULL,
            related_knowledge_json TEXT NOT NULL
        );

        CREATE INDEX idx_knowledge_ch_sec ON knowledge(chapter, section);
        CREATE INDEX idx_terms_ch ON terms(chapter);
        CREATE INDEX idx_corrections_ch ON corrections(chapter);
        CREATE INDEX idx_quotes_ch ON quotes(chapter);
        CREATE INDEX idx_comparisons_ch ON comparisons(chapter);
        CREATE INDEX idx_questions_use_ch ON questions(use, chapter);
        CREATE INDEX idx_teaching_ch ON teaching_cases(chapter);
        CREATE INDEX idx_interview_lang_ch ON interview_qa(lang, chapter);
        """
    )

    cur.execute("INSERT INTO metadata VALUES (?, ?)", ("textbook", curriculum["textbook"]))
    cur.execute("INSERT INTO metadata VALUES (?, ?)", ("credits_hours", curriculum["credits_hours"]))
    cur.execute("INSERT INTO metadata VALUES (?, ?)", ("blueprints", json.dumps(blueprints, ensure_ascii=False)))

    for ch in curriculum["chapters"]:
        cur.execute(
            "INSERT INTO chapters VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                ch["chapter"],
                ch["code"],
                ch["name"],
                ch["pages"],
                ch["summary"],
                json.dumps(ch["sections"], ensure_ascii=False),
                json.dumps(ch.get("reflection_questions", []), ensure_ascii=False),
            ),
        )

    for r in curriculum["routes"]:
        cur.execute(
            "INSERT INTO routes VALUES (?, ?, ?, ?, ?)",
            (
                r["id"],
                r["name"],
                r["reason"],
                json.dumps(r["chapters"], ensure_ascii=False),
                json.dumps(r["ids"], ensure_ascii=False),
            ),
        )

    for k in knowledge:
        cur.execute(
            "INSERT INTO knowledge VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                k["id"], k["chapter"], k["section"], k["subsection"], k["topic"], k["type"],
                k["level"], k["title"], k["book_pages"], k["statement"],
                json.dumps(k["key_points"], ensure_ascii=False),
                json.dumps(k["quotes"], ensure_ascii=False),
                k["conditions"], k["pitfalls"],
                json.dumps(k["keywords"], ensure_ascii=False),
                k["review_prompt"], k["follow_up"],
            ),
        )

    for t in terms:
        cur.execute(
            "INSERT INTO terms VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                t["id"], t["term"], t["en_or_alias"], t["chapter"], t["section"],
                t["book_pages"], t["category"], t["definition"], t["distinction"],
                json.dumps(t["related_knowledge"], ensure_ascii=False),
            ),
        )

    for c in corrections:
        cur.execute(
            "INSERT INTO corrections VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                c["id"], c["chapter"], c["section"], c["title"], c["misconception"],
                c["correction"], c["textbook_rule"],
                json.dumps(c["related_knowledge"], ensure_ascii=False),
            ),
        )

    for qt in quotes:
        cur.execute(
            "INSERT INTO quotes VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                qt["id"], qt["chapter"], qt["book_pages"], qt["speaker"],
                qt["quote"], qt["source"], qt["exam_usage"],
                json.dumps(qt["related_knowledge"], ensure_ascii=False),
            ),
        )

    for cmp in comparisons:
        cur.execute(
            "INSERT INTO comparisons VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                cmp["id"], cmp["chapter"], cmp["title"], cmp["book_pages"],
                json.dumps(cmp["columns"], ensure_ascii=False),
                json.dumps(cmp["rows"], ensure_ascii=False),
                cmp["takeaway"],
                json.dumps(cmp["related_knowledge"], ensure_ascii=False),
            ),
        )

    for q in questions:
        cur.execute(
            "INSERT INTO questions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                q["id"], q["chapter"], q["section"], q["title"], q["kind"], q["difficulty"],
                q["use"], q["points"], q["prompt"],
                json.dumps(q["answer_steps"], ensure_ascii=False),
                json.dumps(q["marking"], ensure_ascii=False),
                json.dumps(q["knowledge"], ensure_ascii=False),
                q["book_pages"], q.get("grading_notes", ""),
            ),
        )

    for tc in teaching:
        cur.execute(
            "INSERT INTO teaching_cases VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                tc["id"], tc["chapter"], tc["section"], tc["topic"],
                json.dumps(tc["keywords"], ensure_ascii=False),
                tc["pages"], tc["prompt"], tc["student"], tc["first_error"],
                tc["reply"], tc["answer"],
                json.dumps(tc["rubric"], ensure_ascii=False),
                tc["equivalent"], tc["variation"],
                json.dumps(tc["knowledge"], ensure_ascii=False),
            ),
        )

    for iq in interview:
        cur.execute(
            "INSERT INTO interview_qa VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                iq["id"], iq["lang"], iq["chapter"], iq["topic"], iq["question"],
                iq["oral_answer"],
                json.dumps(iq["key_points"], ensure_ascii=False),
                json.dumps(iq["follow_ups"], ensure_ascii=False),
                json.dumps(iq["cross_link"], ensure_ascii=False),
            ),
        )

    conn.commit()
    conn.close()

    # Build manifest.json
    ch_counts = {}
    for k in knowledge:
        key = str(k["chapter"])
        ch_counts[key] = ch_counts.get(key, 0) + 1

    section_count = sum(len(c["sections"]) for c in curriculum["chapters"])
    sub_count = sum(
        len(s.get("subsections", [])) if s.get("subsections") else 1
        for c in curriculum["chapters"]
        for s in c["sections"]
    )
    refl_count = sum(len(c.get("reflection_questions", [])) for c in curriculum["chapters"])

    hashes = {name: sha256_file(DB_DIR / name) for name in JSON_FILES}
    hashes["knowledge.sqlite3"] = sha256_file(SQLITE_PATH)

    manifest = {
        "skill": "dialectics-of-nature",
        "version": "1.1.0",
        "schema_version": 2,
        "textbook": curriculum["textbook"],
        "chapters_count": len(curriculum["chapters"]),
        "sections_count": section_count,
        "subsections_count": sub_count,
        "routes_count": len(curriculum["routes"]),
        "knowledge_count": len(knowledge),
        "terms_count": len(terms),
        "corrections_count": len(corrections),
        "quotes_count": len(quotes),
        "comparisons_count": len(comparisons),
        "question_count": len(questions),
        "textbook_reflections_count": refl_count,
        "seminar_practice_count": sum(1 for x in questions if x["use"] == "practice"),
        "model_papers_count": len(blueprints["model_papers"]),
        "writing_methods_count": len(blueprints["writing_methods"]),
        "teaching_cases_count": len(teaching),
        "interview_qa_count": len(interview),
        "interview_zh_count": sum(1 for x in interview if x["lang"] == "zh"),
        "interview_en_count": sum(1 for x in interview if x["lang"] == "en"),
        "diagrams_count": len(list((SKILL_ROOT / "assets").glob("fig*.png"))),
        "chapter_counts": ch_counts,
        "coverage": "《自然辩证法概论（2025年版）》绪论+五章+结束语54个二级目100%全覆盖（85条精讲卡）、85条术语辨析、50条纠错、51条原书引文、10张高频对比表、60道题库（含22思考题+12讨论专题+3套零重合100分模拟卷）、18组四步答疑、48道中英文口试、6张高清知识图解及Word试卷/速查手册一键导出",
        "content_origin": "2025年版教材结构化提炼、页码锚点对照、原创模拟题与评分标准、四步答疑实录、自制矢量知识图解与工科课程应用拓展（不含教材原文扫描件或私人路径）",
        "sha256": hashes,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Built knowledge.sqlite3 and manifest.json successfully!")
    print(json.dumps({k: v for k, v in manifest.items() if k != "sha256"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    build_sqlite()
