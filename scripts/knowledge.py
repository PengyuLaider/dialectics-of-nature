# -*- coding: utf-8 -*-
"""《自然辩证法概论（2025年版）》离线知识库统一检索、抽背、答疑、评分与组卷 CLI。

仅依赖 Python 3.7+ 标准库与内置 sqlite3，路径相对脚本自身解析，不依赖工作目录或个人路径。
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
DB_DIR = SKILL_ROOT / "database"
SQLITE_PATH = DB_DIR / "knowledge.sqlite3"


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(str(SQLITE_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def jload(text: str):
    return json.loads(text) if text else []


def tokenize_query(query: str):
    if not query:
        return []
    raw = [t.strip() for t in re.split(r"[\s,，、；;：:。！？?!（）()]+", query) if t.strip()]
    return raw


def score_match(haystack: str, tokens):
    if not tokens:
        return 1
    low = haystack.lower()
    score = 0
    for tok in tokens:
        t = tok.lower()
        if t in low:
            score += 3 + len(t)
        elif len(t) >= 4 and re.search(r"[\u4e00-\u9fff]", t):
            # Partial CJK bigram fallback for natural-language Chinese questions
            hits = sum(1 for i in range(len(t) - 1) if t[i : i + 2] in low)
            if hits >= 2:
                score += hits
    return score


def print_json(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def row_to_knowledge(r: sqlite3.Row) -> dict:
    return {
        "id": r["id"],
        "chapter": r["chapter"],
        "section": r["section"],
        "subsection": r["subsection"],
        "topic": r["topic"],
        "type": r["type"],
        "level": r["level"],
        "title": r["title"],
        "book_pages": r["book_pages"],
        "statement": r["statement"],
        "key_points": jload(r["key_points_json"]),
        "quotes": jload(r["quotes_json"]),
        "conditions": r["conditions"],
        "pitfalls": r["pitfalls"],
        "keywords": jload(r["keywords_json"]),
        "review_prompt": r["review_prompt"],
        "follow_up": r["follow_up"],
    }


def row_to_question(r: sqlite3.Row) -> dict:
    return {
        "id": r["id"],
        "chapter": r["chapter"],
        "section": r["section"],
        "title": r["title"],
        "kind": r["kind"],
        "difficulty": r["difficulty"],
        "use": r["use"],
        "points": int(r["points"]) if float(r["points"]).is_integer() else r["points"],
        "prompt": r["prompt"],
        "answer_steps": jload(r["answer_steps_json"]),
        "marking": jload(r["marking_json"]),
        "knowledge": jload(r["knowledge_json"]),
        "book_pages": r["book_pages"],
        "grading_notes": r["grading_notes"],
    }


def row_to_teaching(r: sqlite3.Row) -> dict:
    return {
        "id": r["id"],
        "chapter": r["chapter"],
        "section": r["section"],
        "topic": r["topic"],
        "keywords": jload(r["keywords_json"]),
        "pages": r["pages"],
        "prompt": r["prompt"],
        "student": r["student"],
        "first_error": r["first_error"],
        "reply": r["reply"],
        "answer": r["answer"],
        "rubric": jload(r["rubric_json"]),
        "equivalent": r["equivalent"],
        "variation": r["variation"],
        "knowledge": jload(r["knowledge_json"]),
    }


def cmd_outline(args):
    conn = connect()
    if args.chapter is None:
        rows = conn.execute("SELECT * FROM chapters ORDER BY chapter").fetchall()
        out = []
        for r in rows:
            cnt = conn.execute("SELECT COUNT(*) FROM knowledge WHERE chapter=?", (r["chapter"],)).fetchone()[0]
            out.append({
                "chapter": r["chapter"],
                "code": r["code"],
                "name": r["name"],
                "pages": r["pages"],
                "knowledge_count": cnt,
                "summary": r["summary"],
                "sections": [
                    {"id": s["id"], "title": s["title"], "pages": s["pages"], "level": s["level"]}
                    for s in jload(r["sections_json"])
                ],
            })
        print_json(out)
        return

    r = conn.execute("SELECT * FROM chapters WHERE chapter=?", (args.chapter,)).fetchone()
    if not r:
        sys.exit("未找到指定章节号（可用 0—6）。")
    if args.section:
        krows = conn.execute(
            "SELECT * FROM knowledge WHERE chapter=? AND (section=? OR subsection=?) ORDER BY id",
            (args.chapter, args.section, args.section),
        ).fetchall()
    else:
        krows = conn.execute("SELECT * FROM knowledge WHERE chapter=? ORDER BY id", (args.chapter,)).fetchall()
    print_json({
        "chapter": r["chapter"],
        "name": r["name"],
        "pages": r["pages"],
        "summary": r["summary"],
        "sections": jload(r["sections_json"]),
        "reflection_questions": jload(r["reflection_questions_json"]),
        "knowledge_cards": [
            {"id": k["id"], "section": k["section"], "subsection": k["subsection"], "level": k["level"],
             "title": k["title"], "book_pages": k["book_pages"], "statement": k["statement"]}
            for k in krows
        ],
    })


def cmd_section(args):
    conn = connect()
    sec = args.sec_id.strip()
    ch_row = None
    sec_meta = None
    for r in conn.execute("SELECT * FROM chapters ORDER BY chapter").fetchall():
        for s in jload(r["sections_json"]):
            if s["id"] == sec or any(sub["id"] == sec for sub in s.get("subsections", [])):
                ch_row = r
                sec_meta = s
                break
        if ch_row:
            break
    if not ch_row:
        sys.exit("未找到节号：" + sec)
    krows = conn.execute(
        "SELECT * FROM knowledge WHERE section=? OR subsection=? ORDER BY id", (sec, sec)
    ).fetchall()
    trows = conn.execute("SELECT * FROM terms WHERE section=? ORDER BY id", (sec,)).fetchall()
    erows = conn.execute("SELECT * FROM corrections WHERE section=? ORDER BY id", (sec,)).fetchall()
    qrows = conn.execute("SELECT * FROM questions WHERE section=? ORDER BY id", (sec,)).fetchall()
    print_json({
        "chapter": ch_row["chapter"],
        "chapter_name": ch_row["name"],
        "section": sec_meta,
        "knowledge": [row_to_knowledge(k) for k in krows],
        "terms": [{"id": t["id"], "term": t["term"], "pages": t["book_pages"], "definition": t["definition"]} for t in trows],
        "corrections": [{"id": e["id"], "title": e["title"], "correction": e["correction"]} for e in erows],
        "questions": [{"id": q["id"], "kind": q["kind"], "points": q["points"], "title": q["title"]} for q in qrows],
    })


def cmd_search(args):
    conn = connect()
    tokens = tokenize_query(args.query)
    sql = "SELECT * FROM knowledge"
    params = []
    if args.chapter is not None:
        sql += " WHERE chapter=?"
        params.append(args.chapter)
    scored = []
    for r in conn.execute(sql, params).fetchall():
        k = row_to_knowledge(r)
        hay = " ".join([
            k["id"], k["title"], k["topic"], k["statement"],
            " ".join(k["key_points"]), " ".join(k["keywords"]), k["pitfalls"], k["conditions"]
        ])
        sc = score_match(hay, tokens)
        if sc > 0:
            scored.append((sc, k))
    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    results = [
        {"id": k["id"], "chapter": k["chapter"], "section": k["section"], "level": k["level"],
         "title": k["title"], "book_pages": k["book_pages"], "statement": k["statement"]}
        for _, k in scored[: args.limit]
    ]
    print_json({"query": args.query, "count": len(results), "results": results})


def cmd_get(args):
    conn = connect()
    rid = args.id.strip().upper()
    if rid.startswith("K"):
        r = conn.execute("SELECT * FROM knowledge WHERE UPPER(id)=?", (rid,)).fetchone()
        if not r:
            sys.exit("未找到知识卡：" + rid)
        k = row_to_knowledge(r)
        if args.student:
            print_json({
                "id": k["id"], "chapter": k["chapter"], "section": k["section"],
                "level": k["level"], "review_prompt": k["review_prompt"],
            })
        else:
            print_json(k)
        return

    if rid.startswith("QT"):
        r = conn.execute("SELECT * FROM quotes WHERE UPPER(id)=?", (rid,)).fetchone()
        if not r:
            sys.exit("未找到引文：" + rid)
        print_json({
            "id": r["id"], "chapter": r["chapter"], "book_pages": r["book_pages"],
            "speaker": r["speaker"], "quote": r["quote"], "source": r["source"],
            "exam_usage": r["exam_usage"], "related_knowledge": jload(r["related_knowledge_json"]),
        })
        return

    if rid.startswith("CMP"):
        r = conn.execute("SELECT * FROM comparisons WHERE UPPER(id)=?", (rid,)).fetchone()
        if not r:
            sys.exit("未找到对比表：" + rid)
        print_json({
            "id": r["id"], "chapter": r["chapter"], "title": r["title"], "book_pages": r["book_pages"],
            "columns": jload(r["columns_json"]), "rows": jload(r["rows_json"]),
            "takeaway": r["takeaway"], "related_knowledge": jload(r["related_knowledge_json"]),
        })
        return

    if rid.startswith("Q") or rid.startswith("R"):
        r = conn.execute("SELECT * FROM questions WHERE UPPER(id)=?", (rid,)).fetchone()
        if not r:
            sys.exit("未找到题目：" + rid)
        q = row_to_question(r)
        if args.grade:
            scores = [float(x) for x in args.grade]
            marking = q["marking"]
            if len(scores) != len(marking):
                sys.exit("输入分项数({})与本题评分项数({})不一致，评分项为：{}".format(len(scores), len(marking), marking))
            details = []
            for idx, (got, full) in enumerate(zip(scores, marking), 1):
                if got < 0 or got > full:
                    sys.exit("第 {} 项得分 {} 超出 [0, {}] 范围。".format(idx, got, full))
                step_txt = q["answer_steps"][idx - 1] if idx - 1 < len(q["answer_steps"]) else ""
                details.append({"step": idx, "got": got, "full": full, "lost": round(full - got, 2), "rubric": step_txt})
            total_got = round(sum(scores), 2)
            print_json({
                "id": q["id"], "title": q["title"], "total_got": total_got, "total_full": q["points"],
                "ratio": "{:.1f}%".format(100.0 * total_got / q["points"]),
                "details": details,
                "weak_steps": [d["step"] for d in details if d["lost"] > 0],
                "grading_notes": q["grading_notes"],
            })
            return
        if args.student:
            print_json({
                "id": q["id"], "chapter": q["chapter"], "kind": q["kind"],
                "difficulty": q["difficulty"], "points": q["points"], "prompt": q["prompt"],
            })
            return
        if args.with_knowledge:
            principles = []
            for kid in q["knowledge"]:
                kr = conn.execute("SELECT * FROM knowledge WHERE id=?", (kid,)).fetchone()
                if kr:
                    principles.append({
                        "id": kr["id"], "title": kr["title"], "book_pages": kr["book_pages"],
                        "statement": kr["statement"], "conditions": kr["conditions"],
                    })
            q["principles"] = principles
        print_json(q)
        return

    if rid.startswith("TC"):
        r = conn.execute("SELECT * FROM teaching_cases WHERE UPPER(id)=?", (rid,)).fetchone()
        if not r:
            sys.exit("未找到答疑案例：" + rid)
        print_json(row_to_teaching(r))
        return

    if rid.startswith("T"):
        r = conn.execute("SELECT * FROM terms WHERE UPPER(id)=?", (rid,)).fetchone()
        if not r:
            sys.exit("未找到术语：" + rid)
        print_json({
            "id": r["id"], "term": r["term"], "en_or_alias": r["en_or_alias"],
            "chapter": r["chapter"], "section": r["section"], "book_pages": r["book_pages"],
            "category": r["category"], "definition": r["definition"], "distinction": r["distinction"],
            "related_knowledge": jload(r["related_knowledge_json"]),
        })
        return

    if rid.startswith("E"):
        r = conn.execute("SELECT * FROM corrections WHERE UPPER(id)=?", (rid,)).fetchone()
        if not r:
            sys.exit("未找到纠错条目：" + rid)
        print_json({
            "id": r["id"], "chapter": r["chapter"], "section": r["section"], "title": r["title"],
            "misconception": r["misconception"], "correction": r["correction"],
            "textbook_rule": r["textbook_rule"], "related_knowledge": jload(r["related_knowledge_json"]),
        })
        return

    if rid.startswith("IQ"):
        r = conn.execute("SELECT * FROM interview_qa WHERE UPPER(id)=?", (rid,)).fetchone()
        if not r:
            sys.exit("未找到口试/讨论问答：" + rid)
        if args.student:
            print_json({"id": r["id"], "lang": r["lang"], "chapter": r["chapter"], "topic": r["topic"], "question": r["question"]})
        else:
            print_json({
                "id": r["id"], "lang": r["lang"], "chapter": r["chapter"], "topic": r["topic"],
                "question": r["question"], "oral_answer": r["oral_answer"],
                "key_points": jload(r["key_points_json"]), "follow_ups": jload(r["follow_ups_json"]),
                "cross_link": jload(r["cross_link_json"]),
            })
        return

    sys.exit("不支持的编号前缀（支持 K/T/E/QT/CMP/Q/R/TC/IQ）：" + rid)


def cmd_quotes(args):
    conn = connect()
    sql = "SELECT * FROM quotes"
    params = []
    if args.chapter is not None:
        sql += " WHERE chapter=?"
        params.append(args.chapter)
    tokens = tokenize_query(args.query or "")
    scored = []
    for r in conn.execute(sql, params).fetchall():
        hay = " ".join([r["id"], r["speaker"], r["quote"], r["source"], r["exam_usage"], r["book_pages"]])
        sc = score_match(hay, tokens)
        if sc > 0:
            scored.append((sc, {
                "id": r["id"], "chapter": r["chapter"], "book_pages": r["book_pages"],
                "speaker": r["speaker"], "quote": r["quote"], "source": r["source"],
                "exam_usage": r["exam_usage"], "related_knowledge": jload(r["related_knowledge_json"]),
            }))
    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    print_json({"count": min(len(scored), args.limit), "quotes": [x[1] for x in scored[: args.limit]]})


def cmd_compare(args):
    conn = connect()
    sql = "SELECT * FROM comparisons"
    params = []
    if args.chapter is not None:
        sql += " WHERE chapter=?"
        params.append(args.chapter)
    tokens = tokenize_query(args.query or "")
    scored = []
    for r in conn.execute(sql, params).fetchall():
        rows = jload(r["rows_json"])
        hay = " ".join([r["id"], r["title"], r["takeaway"], " ".join(" ".join(row) for row in rows)])
        sc = score_match(hay, tokens)
        if sc > 0:
            scored.append((sc, {
                "id": r["id"], "chapter": r["chapter"], "title": r["title"], "book_pages": r["book_pages"],
                "columns": jload(r["columns_json"]), "rows": rows,
                "takeaway": r["takeaway"], "related_knowledge": jload(r["related_knowledge_json"]),
            }))
    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    print_json({"count": min(len(scored), args.limit), "comparisons": [x[1] for x in scored[: args.limit]]})


def cmd_terms(args):
    conn = connect()
    sql = "SELECT * FROM terms"
    params = []
    if args.chapter is not None:
        sql += " WHERE chapter=?"
        params.append(args.chapter)
    tokens = tokenize_query(args.query or "")
    scored = []
    for r in conn.execute(sql, params).fetchall():
        hay = " ".join([r["id"], r["term"], r["en_or_alias"], r["category"], r["definition"], r["distinction"]])
        sc = score_match(hay, tokens)
        if sc > 0:
            item = {
                "id": r["id"], "term": r["term"], "en_or_alias": r["en_or_alias"],
                "chapter": r["chapter"], "section": r["section"], "book_pages": r["book_pages"],
                "category": r["category"],
            }
            if not args.student:
                item["definition"] = r["definition"]
                item["distinction"] = r["distinction"]
                item["related_knowledge"] = jload(r["related_knowledge_json"])
            scored.append((sc, item))
    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    print_json({"count": min(len(scored), args.limit), "terms": [x[1] for x in scored[: args.limit]]})


def cmd_corrections(args):
    conn = connect()
    sql = "SELECT * FROM corrections"
    params = []
    if args.chapter is not None:
        sql += " WHERE chapter=?"
        params.append(args.chapter)
    tokens = tokenize_query(args.query or "")
    scored = []
    for r in conn.execute(sql, params).fetchall():
        hay = " ".join([r["id"], r["title"], r["misconception"], r["correction"], r["textbook_rule"]])
        sc = score_match(hay, tokens)
        if sc > 0:
            scored.append((sc, {
                "id": r["id"], "chapter": r["chapter"], "section": r["section"], "title": r["title"],
                "misconception": r["misconception"], "correction": r["correction"],
                "textbook_rule": r["textbook_rule"], "related_knowledge": jload(r["related_knowledge_json"]),
            }))
    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    print_json({"count": min(len(scored), args.limit), "corrections": [x[1] for x in scored[: args.limit]]})


def cmd_drill(args):
    action = args.action
    if not action or action == "知识抽背":
        cmd_review(args)
        return
    conn = connect()
    if action == "概念默写":
        sql, params = "SELECT * FROM terms", []
        if args.chapter is not None:
            sql += " WHERE chapter=?"
            params.append(args.chapter)
        rows = conn.execute(sql + " ORDER BY id", params).fetchall()[: args.limit]
        items = []
        for r in rows:
            obj = {"id": r["id"], "chapter": r["chapter"], "term": r["term"], "en_or_alias": r["en_or_alias"]}
            if not args.student:
                obj["definition"] = r["definition"]
                obj["distinction"] = r["distinction"]
                obj["book_pages"] = r["book_pages"]
            items.append(obj)
        print_json({"action": action, "count": len(items), "items": items})
        return
    if action == "辨析纠错":
        sql, params = "SELECT * FROM corrections", []
        if args.chapter is not None:
            sql += " WHERE chapter=?"
            params.append(args.chapter)
        rows = conn.execute(sql + " ORDER BY id", params).fetchall()[: args.limit]
        items = []
        for r in rows:
            obj = {"id": r["id"], "chapter": r["chapter"], "title": r["title"], "misconception": r["misconception"]}
            if not args.student:
                obj["correction"] = r["correction"]
                obj["textbook_rule"] = r["textbook_rule"]
            items.append(obj)
        print_json({"action": action, "count": len(items), "items": items})
        return
    if action in ("思考题", "讨论专题"):
        use_val = "textbook_reflection" if action == "思考题" else "practice"
        clauses, params = ["use=?"], [use_val]
        if args.chapter is not None:
            clauses.append("chapter=?")
            params.append(args.chapter)
        rows = conn.execute("SELECT * FROM questions WHERE " + " AND ".join(clauses) + " ORDER BY id", params).fetchall()[: args.limit]
        items = []
        for r in rows:
            q = row_to_question(r)
            if args.student:
                items.append({"id": q["id"], "chapter": q["chapter"], "kind": q["kind"], "points": q["points"], "prompt": q["prompt"]})
            else:
                items.append(q)
        print_json({"action": action, "count": len(items), "items": items})
        return
    if action == "口试演练":
        sql, params = "SELECT * FROM interview_qa", []
        if args.chapter is not None:
            sql += " WHERE chapter=?"
            params.append(args.chapter)
        rows = conn.execute(sql + " ORDER BY id", params).fetchall()[: args.limit]
        items = []
        for r in rows:
            obj = {"id": r["id"], "lang": r["lang"], "chapter": r["chapter"], "topic": r["topic"], "question": r["question"]}
            if not args.student:
                obj["oral_answer"] = r["oral_answer"]
                obj["key_points"] = jload(r["key_points_json"])
            items.append(obj)
        print_json({"action": action, "count": len(items), "items": items})
        return


def cmd_review(args):
    conn = connect()
    clauses, params = [], []
    if args.id:
        clauses.append("UPPER(id)=?")
        params.append(args.id.strip().upper())
    if args.chapter is not None:
        clauses.append("chapter=?")
        params.append(args.chapter)
    if args.section:
        clauses.append("(section=? OR subsection=?)")
        params.extend([args.section.strip(), args.section.strip()])
    if args.level:
        clauses.append("level=?")
        params.append(args.level.strip())
    sql = "SELECT * FROM knowledge"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY id"
    rows = conn.execute(sql, params).fetchall()[: args.limit]
    items = []
    for r in rows:
        k = row_to_knowledge(r)
        if args.follow_only:
            items.append({"id": k["id"], "section": k["section"], "follow_up": k["follow_up"]})
        elif args.student:
            obj = {
                "id": k["id"], "chapter": k["chapter"], "section": k["section"],
                "level": k["level"], "review_prompt": k["review_prompt"],
            }
            if args.follow:
                obj["follow_up"] = k["follow_up"]
            items.append(obj)
        else:
            items.append(k)
    print_json({"count": len(items), "items": items})


def cmd_routes(args):
    conn = connect()
    if args.route_id:
        r = conn.execute("SELECT * FROM routes WHERE UPPER(id)=?", (args.route_id.strip().upper(),)).fetchone()
        if not r:
            sys.exit("未找到路径：" + args.route_id)
        ids = jload(r["ids_json"])
        cards = []
        for cid in ids:
            kr = conn.execute("SELECT id, chapter, section, title, book_pages, statement FROM knowledge WHERE id=?", (cid,)).fetchone()
            if kr:
                cards.append(dict(kr))
        print_json({"id": r["id"], "name": r["name"], "reason": r["reason"], "chapters": jload(r["chapters_json"]), "cards": cards})
        return
    rows = conn.execute("SELECT * FROM routes ORDER BY id").fetchall()
    print_json([
        {"id": r["id"], "name": r["name"], "chapters": jload(r["chapters_json"]), "reason": r["reason"], "ids": jload(r["ids_json"])}
        for r in rows
    ])


def cmd_teaching(args):
    conn = connect()
    sql = "SELECT * FROM teaching_cases"
    params = []
    if args.chapter is not None:
        sql += " WHERE chapter=?"
        params.append(args.chapter)
    tokens = tokenize_query(args.query or "")
    scored = []
    for r in conn.execute(sql, params).fetchall():
        tc = row_to_teaching(r)
        hay = " ".join([tc["id"], tc["topic"], tc["prompt"], tc["student"], tc["first_error"], " ".join(tc["keywords"])])
        sc = score_match(hay, tokens)
        if sc > 0:
            scored.append((sc, tc))
    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    out = []
    view = args.view
    for _, tc in scored[: args.limit]:
        if view == "学生":
            out.append({"id": tc["id"], "chapter": tc["chapter"], "topic": tc["topic"], "prompt": tc["prompt"]})
        elif view == "答疑":
            out.append({
                "id": tc["id"], "chapter": tc["chapter"], "pages": tc["pages"], "topic": tc["topic"],
                "prompt": tc["prompt"], "student": tc["student"], "first_error": tc["first_error"],
                "reply": tc["reply"], "variation": tc["variation"], "knowledge": tc["knowledge"],
            })
        elif view == "评分":
            out.append({
                "id": tc["id"], "chapter": tc["chapter"], "pages": tc["pages"], "topic": tc["topic"],
                "prompt": tc["prompt"], "answer": tc["answer"], "rubric": tc["rubric"], "equivalent": tc["equivalent"],
            })
        elif view == "命题":
            out.append({
                "id": tc["id"], "chapter": tc["chapter"], "pages": tc["pages"], "topic": tc["topic"],
                "prompt": tc["prompt"], "variation": tc["variation"], "first_error_trap": tc["first_error"],
                "knowledge": tc["knowledge"],
            })
        else:
            out.append(tc)
    print_json({"view": view, "count": len(out), "cases": out})


def cmd_questions(args):
    conn = connect()
    clauses, params = [], []
    if args.chapter is not None:
        clauses.append("chapter=?")
        params.append(args.chapter)
    if args.use:
        clauses.append("use=?")
        params.append(args.use)
    if args.kind:
        clauses.append("kind=?")
        params.append(args.kind)
    if args.difficulty:
        clauses.append("difficulty=?")
        params.append(args.difficulty)
    sql = "SELECT * FROM questions"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY id"
    rows = conn.execute(sql, params).fetchall()
    res = []
    for r in rows:
        q = row_to_question(r)
        if args.knowledge and args.knowledge.strip().upper() not in [k.upper() for k in q["knowledge"]]:
            continue
        if args.student:
            res.append({"id": q["id"], "chapter": q["chapter"], "kind": q["kind"], "difficulty": q["difficulty"], "points": q["points"], "prompt": q["prompt"]})
        else:
            res.append(q)
    print_json({"count": min(len(res), args.limit), "questions": res[: args.limit]})


def cmd_blueprint(args):
    conn = connect()
    bp = json.loads(conn.execute("SELECT value FROM metadata WHERE key='blueprints'").fetchone()["value"])
    ch_bps = bp["chapter_blueprints"]
    if args.chapter is not None:
        ch_bps = [x for x in ch_bps if x["chapter"] == args.chapter]
    if args.difficulty:
        out = []
        for item in ch_bps:
            copy = dict(item)
            copy["difficulty_calibration"] = {args.difficulty: item["difficulty_calibration"].get(args.difficulty, "")}
            out.append(copy)
        ch_bps = out
    print_json({"chapter_blueprints": ch_bps, "available_papers": list(bp["model_papers"].keys())})


def cmd_methods(args):
    conn = connect()
    bp = json.loads(conn.execute("SELECT value FROM metadata WHERE key='blueprints'").fetchone()["value"])
    methods = bp["writing_methods"]
    if args.query:
        tokens = tokenize_query(args.query)
        methods = [m for m in methods if score_match(" ".join([m["id"], m["name"], m["kind"], m["rule"]]), tokens) > 0]
    print_json({"count": len(methods), "methods": methods})


def cmd_interview(args):
    conn = connect()
    clauses, params = [], []
    if args.lang:
        clauses.append("lang=?")
        params.append(args.lang.lower())
    if args.chapter is not None:
        clauses.append("chapter=?")
        params.append(args.chapter)
    sql = "SELECT * FROM interview_qa"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY id"
    rows = conn.execute(sql, params).fetchall()[: args.limit]
    items = []
    for r in rows:
        if args.student:
            items.append({"id": r["id"], "lang": r["lang"], "chapter": r["chapter"], "topic": r["topic"], "question": r["question"]})
        else:
            items.append({
                "id": r["id"], "lang": r["lang"], "chapter": r["chapter"], "topic": r["topic"],
                "question": r["question"], "oral_answer": r["oral_answer"],
                "key_points": jload(r["key_points_json"]), "follow_ups": jload(r["follow_ups_json"]),
                "cross_link": jload(r["cross_link_json"]),
            })
    print_json({"count": len(items), "items": items})


def build_paper_payload(paper_name: str):
    conn = connect()
    bp = json.loads(conn.execute("SELECT value FROM metadata WHERE key='blueprints'").fetchone()["value"])
    papers = bp["model_papers"]
    if paper_name not in papers:
        sys.exit("未知试卷名：{}（可选：{}）".format(paper_name, "、".join(papers.keys())))
    p = papers[paper_name]
    sections = []
    for sec in p["sections"]:
        qs = []
        for qid in sec["question_ids"]:
            r = conn.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
            qs.append(row_to_question(r))
        sections.append({"name": sec["name"], "questions": qs})
    return {
        "title": p["title"],
        "mode": p["mode"],
        "minutes": p["minutes"],
        "total_points": p["total_points"],
        "sections": sections,
    }


def render_student_markdown(payload: dict) -> str:
    lines = [
        "# " + payload["title"],
        "",
        "考试形式：{}　｜　考试时间：{} 分钟　｜　满分：{} 分".format(
            payload.get("mode", "闭卷"), payload.get("minutes", 120), payload["total_points"]
        ),
        "",
    ]
    qno = 1
    for sec in payload["sections"]:
        lines += ["## " + sec["name"], ""]
        for q in sec["questions"]:
            lines += ["{}.（{} 分）{}".format(qno, q["points"], q["prompt"]), ""]
            qno += 1
    return "\n".join(lines).strip() + "\n"


def cmd_exam_paper(args):
    payload = build_paper_payload(args.paper)
    if args.view == "数据":
        print_json(payload)
        return
    if args.view == "学生":
        print(render_student_markdown(payload))
        return
    # 教师视图
    lines = [render_student_markdown(payload).strip(), "", "---", "", "## 教师参考答案与评分标准", ""]
    qno = 1
    for sec in payload["sections"]:
        lines += ["### " + sec["name"], ""]
        for q in sec["questions"]:
            lines += ["#### 第 {} 题（{} · {} 分 · 2025版 p.{}）".format(qno, q["id"], q["points"], q.get("book_pages", "-")), ""]
            for st in q["answer_steps"]:
                lines.append("- " + st)
            lines += [
                "- **评分分配**：{}　｜　**评分说明**：{}".format(q["marking"], q.get("grading_notes", "")),
                "",
            ]
            qno += 1
    print("\n".join(lines))


def cmd_student_paper(args):
    data = json.loads(Path(args.json_path).read_text(encoding="utf-8-sig"))
    print(render_student_markdown(data))


def cmd_paper_check(args):
    data = json.loads(Path(args.json_path).read_text(encoding="utf-8-sig"))
    issues = []
    declared_total = data.get("total_points")
    sum_points = 0.0
    seen_prompts = {}
    qno = 0
    placeholder_re = re.compile(r"(?:^|\s)(?:略|待补|TODO|TBD|待完善)(?:$|\s|[。！!])")
    sub_re = re.compile(r"[（(](\d+)[）)]")

    for sec in data.get("sections", []):
        for q in sec.get("questions", []):
            qno += 1
            pts = float(q.get("points", 0))
            sum_points += pts
            marking = q.get("marking")
            if marking is not None:
                m_sum = sum(float(x) for x in marking)
                if abs(m_sum - pts) > 1e-6:
                    issues.append("第 {} 题评分项合计({}) != 题面分值({})".format(qno, m_sum, pts))
            prompt = (q.get("prompt") or "").strip()
            if not prompt:
                issues.append("第 {} 题题干为空".format(qno))
            norm = re.sub(r"\s+", "", prompt)
            if norm in seen_prompts:
                issues.append("第 {} 题与第 {} 题题干重复".format(qno, seen_prompts[norm]))
            else:
                seen_prompts[norm] = qno

            if args.require_answers:
                steps = q.get("answer_steps") or []
                if not steps:
                    issues.append("第 {} 题缺少参考答案（answer_steps）".format(qno))
                else:
                    if marking is not None and len(steps) != len(marking):
                        issues.append("第 {} 题 answer_steps 条数({}) != marking 项数({})".format(qno, len(steps), len(marking)))
                    for idx, st in enumerate(steps, 1):
                        if not st.strip() or placeholder_re.search(st):
                            issues.append("第 {} 题第 {} 步答案含占位符或为空".format(qno, idx))
                    # Check explicit sub-questions in prompt match answer numbering
                    p_subs = sorted(set(sub_re.findall(prompt)))
                    if len(p_subs) >= 2:
                        a_text = "\n".join(steps)
                        a_subs = set(sub_re.findall(a_text))
                        missing = [s for s in p_subs if s not in a_subs]
                        if missing:
                            issues.append("第 {} 题参考答案缺少小问编号：{}".format(qno, missing))

    if declared_total is not None and abs(float(declared_total) - sum_points) > 1e-6:
        issues.append("卷面声明总分({}) != 各题分值合计({})".format(declared_total, sum_points))

    result = {
        "file": str(args.json_path),
        "question_count": qno,
        "computed_points": int(sum_points) if sum_points.is_integer() else sum_points,
        "declared_points": declared_total,
        "passed": len(issues) == 0,
        "issues": issues,
    }
    print_json(result)
    if issues:
        sys.exit(1)


def cmd_stats(_args):
    manifest = json.loads((DB_DIR / "manifest.json").read_text(encoding="utf-8-sig"))
    out = {k: v for k, v in manifest.items() if k != "sha256"}
    print_json(out)


def build_parser():
    p = argparse.ArgumentParser(description="《自然辩证法概论（2025年版）》离线知识库 CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("outline", help="按章/节浏览课程目录与知识卡")
    sp.add_argument("--chapter", type=int, default=None)
    sp.add_argument("--section", type=str, default=None)
    sp.set_defaults(func=cmd_outline)

    sp = sub.add_parser("section", help="查单节全部知识、术语、纠错与题库")
    sp.add_argument("sec_id", type=str)
    sp.set_defaults(func=cmd_section)

    sp = sub.add_parser("search", help="关键词/自然语言检索知识卡")
    sp.add_argument("query", type=str)
    sp.add_argument("--chapter", type=int, default=None)
    sp.add_argument("--limit", type=int, default=6)
    sp.set_defaults(func=cmd_search)

    sp = sub.add_parser("get", help="按编号精查 K/T/E/Q/R/TC/IQ 记录（支持 --student/--with-knowledge/--grade）")
    sp.add_argument("id", type=str)
    sp.add_argument("--student", action="store_true")
    sp.add_argument("--with-knowledge", action="store_true")
    sp.add_argument("--grade", nargs="+", default=None)
    sp.set_defaults(func=cmd_get)

    sp = sub.add_parser("terms", help="查核心术语、学者与易混辨析")
    sp.add_argument("query", nargs="?", default="")
    sp.add_argument("--chapter", type=int, default=None)
    sp.add_argument("--student", action="store_true")
    sp.add_argument("--limit", type=int, default=10)
    sp.set_defaults(func=cmd_terms)

    sp = sub.add_parser("corrections", help="查高频易错点与纠错规则")
    sp.add_argument("query", nargs="?", default="")
    sp.add_argument("--chapter", type=int, default=None)
    sp.add_argument("--limit", type=int, default=8)
    sp.set_defaults(func=cmd_corrections)

    sp = sub.add_parser("quotes", help="按人物/关键词/章节查 2025 版原书权威引文")
    sp.add_argument("query", nargs="?", default="")
    sp.add_argument("--chapter", type=int, default=None)
    sp.add_argument("--limit", type=int, default=8)
    sp.set_defaults(func=cmd_quotes)

    sp = sub.add_parser("compare", help="查 10 大高频横向对比表")
    sp.add_argument("query", nargs="?", default="")
    sp.add_argument("--chapter", type=int, default=None)
    sp.add_argument("--limit", type=int, default=5)
    sp.set_defaults(func=cmd_compare)

    sp = sub.add_parser("review", help="分节抽背、分级自测与变条件追问")
    sp.add_argument("--id", type=str, default=None)
    sp.add_argument("--chapter", type=int, default=None)
    sp.add_argument("--section", type=str, default=None)
    sp.add_argument("--level", type=str, default=None, choices=["必背", "核心掌握", "理解"])
    sp.add_argument("--student", action="store_true")
    sp.add_argument("--follow", action="store_true")
    sp.add_argument("--follow-only", action="store_true")
    sp.add_argument("--limit", type=int, default=5)
    sp.set_defaults(func=cmd_review)

    sp = sub.add_parser("drill", help="分章专项训练（支持知识抽背/概念默写/辨析纠错/思考题/讨论专题/口试演练）")
    sp.add_argument("--id", type=str, default=None)
    sp.add_argument("--chapter", type=int, default=None)
    sp.add_argument("--section", type=str, default=None)
    sp.add_argument("--level", type=str, default=None, choices=["必背", "核心掌握", "理解"])
    sp.add_argument("--action", type=str, default="知识抽背", choices=["知识抽背", "概念默写", "辨析纠错", "思考题", "讨论专题", "口试演练"])
    sp.add_argument("--student", action="store_true")
    sp.add_argument("--follow", action="store_true")
    sp.add_argument("--follow-only", action="store_true")
    sp.add_argument("--limit", type=int, default=5)
    sp.set_defaults(func=cmd_drill)

    sp = sub.add_parser("routes", help="查 8 条跨章综合逻辑路径")
    sp.add_argument("route_id", nargs="?", default=None)
    sp.set_defaults(func=cmd_routes)

    sp = sub.add_parser("teaching", help="查学生错解四步答疑与评分案例")
    sp.add_argument("query", nargs="?", default="")
    sp.add_argument("--chapter", type=int, default=None)
    sp.add_argument("--view", type=str, default="答疑", choices=["学生", "答疑", "评分", "命题", "全部"])
    sp.add_argument("--limit", type=int, default=3)
    sp.set_defaults(func=cmd_teaching)

    sp = sub.add_parser("questions", help="检索原创题库与 22 道原书思考题")
    sp.add_argument("--chapter", type=int, default=None)
    sp.add_argument("--use", type=str, default=None)
    sp.add_argument("--kind", type=str, default=None)
    sp.add_argument("--difficulty", type=str, default=None)
    sp.add_argument("--knowledge", type=str, default=None)
    sp.add_argument("--student", action="store_true")
    sp.add_argument("--limit", type=int, default=10)
    sp.set_defaults(func=cmd_questions)

    sp = sub.add_parser("blueprint", help="查分章命题蓝图与三档难度校准")
    sp.add_argument("--chapter", type=int, default=None)
    sp.add_argument("--difficulty", type=str, default=None, choices=["基础", "常规", "提高"])
    sp.set_defaults(func=cmd_blueprint)

    sp = sub.add_parser("methods", help="查 12 种典型考法与评分模板")
    sp.add_argument("query", nargs="?", default="")
    sp.set_defaults(func=cmd_methods)

    sp = sub.add_parser("interview", help="查中英文课堂讨论与口试答辩问答")
    sp.add_argument("--lang", type=str, default=None, choices=["zh", "en"])
    sp.add_argument("--chapter", type=int, default=None)
    sp.add_argument("--student", action="store_true")
    sp.add_argument("--limit", type=int, default=6)
    sp.set_defaults(func=cmd_interview)

    sp = sub.add_parser("exam-paper", help="输出内置三套零重合 100 分模拟卷")
    sp.add_argument("--paper", type=str, default="闭卷期末A", choices=["闭卷期末A", "开卷论析B", "专题冲刺C"])
    sp.add_argument("--view", type=str, default="学生", choices=["学生", "教师", "数据"])
    sp.set_defaults(func=cmd_exam_paper)

    sp = sub.add_parser("student-paper", help="将自定义试卷 JSON 排版为 Markdown 学生卷")
    sp.add_argument("json_path", type=str)
    sp.set_defaults(func=cmd_student_paper)

    sp = sub.add_parser("paper-check", help="核对试卷 JSON 的总分、分项分值、重复题干与参考答案")
    sp.add_argument("json_path", type=str)
    sp.add_argument("--require-answers", action="store_true")
    sp.set_defaults(func=cmd_paper_check)

    sp = sub.add_parser("stats", help="查看数据库统计与版本清单")
    sp.set_defaults(func=cmd_stats)

    return p


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
