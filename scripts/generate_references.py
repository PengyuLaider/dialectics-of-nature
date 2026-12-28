# -*- coding: utf-8 -*-
"""Generate synchronized Markdown manuals in references/ directly from database/*.json."""
from __future__ import annotations

import json
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
DB_DIR = SKILL_ROOT / "database"
REF_DIR = SKILL_ROOT / "references"
CH_DIR = REF_DIR / "chapters"
CH_DIR.mkdir(parents=True, exist_ok=True)


def load(name: str):
    return json.loads((DB_DIR / name).read_text(encoding="utf-8-sig"))


CH_FILENAMES = {
    0: "ch-00-intro.md",
    1: "ch-01-nature.md",
    2: "ch-02-scitech.md",
    3: "ch-03-method.md",
    4: "ch-04-society.md",
    5: "ch-05-china.md",
    6: "ch-06-epilogue.md",
}


def generate_all():
    cur = load("curriculum.json")
    cards = load("knowledge.json")
    terms = load("terms.json")
    corrs = load("corrections.json")
    qs = load("question_bank.json")
    bp = load("blueprints.json")
    tcs = load("teaching_cases.json")
    iqs = load("interview_qa.json")

    q_by_id = {x["id"]: x for x in qs}

    # 1. references/knowledge.md (Master Map)
    lines = [
        "# 《自然辩证法概论（2025年版）》全书知识体系总目录",
        "",
        f"基准教材：{cur['textbook']}（{cur['credits_hours']}）。",
        "",
        "## 一、分章精讲入口",
        "",
        "| 章次 | 名称 | 2025版页码 | 知识卡数 | 精讲手册 |",
        "|---|---|---|---:|---|",
    ]
    for ch in cur["chapters"]:
        cnum = ch["chapter"]
        cnt = sum(1 for k in cards if k["chapter"] == cnum)
        fname = CH_FILENAMES[cnum]
        lines.append(f"| {ch['code']} | {ch['name']} | pp.{ch['pages']} | {cnt} | [{fname}](chapters/{fname}) |")
    lines += ["", "## 二、8 条跨章综合逻辑路径（`knowledge.py routes`）", ""]
    for r in cur["routes"]:
        lines.append(f"- **{r['id']} {r['name']}**（涉及章：{', '.join(str(x) for x in r['chapters'])}）：{r['reason']}")
        lines.append(f"  - 关联知识卡：`{' → '.join(r['ids'])}`")
    (REF_DIR / "knowledge.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 2. Per-chapter manuals (references/chapters/ch-00..ch-06.md)
    for ch in cur["chapters"]:
        cnum = ch["chapter"]
        ch_cards = [k for k in cards if k["chapter"] == cnum]
        ch_terms = [t for t in terms if t["chapter"] == cnum]
        ch_corrs = [e for e in corrs if e["chapter"] == cnum]

        out = [
            f"# {ch['name']}（2025年版 pp.{ch['pages']}）",
            "",
            f"> **本章主旨**：{ch['summary']}",
            "",
            "## 节次结构与掌握层级",
            "",
        ]
        for s in ch["sections"]:
            out.append(f"- **{s['id']} {s['title']}**（p.{s['pages']} · `{s['level']}`）")
            for sub in s.get("subsections", []):
                out.append(f"  - `{sub['id']}` {sub['title']}（p.{sub['pages']}）")

        out += ["", f"## 核心知识精讲卡（共 {len(ch_cards)} 条）", ""]
        for k in ch_cards:
            out += [
                f"### {k['id']}　{k['title']}",
                f"- **归属**：{k['section']}（{k['subsection']}）｜**类型**：{k['type']}｜**层级**：`{k['level']}`｜**2025版页码**：p.{k['book_pages']}",
                f"- **核心论断**：{k['statement']}",
                "- **分点展开**：",
            ]
            for pt in k["key_points"]:
                out.append(f"  - {pt}")
            if k["quotes"]:
                out.append("- **教材关键原句/引文**：")
                for qt in k["quotes"]:
                    out.append(f"  > {qt}")
            out += [
                f"- **作答条件与口径**：{k['conditions']}",
                f"- **高频易错点**：{k['pitfalls']}",
                f"- **抽背自测问**：{k['review_prompt']}",
                f"- **变条件追问**：{k['follow_up']}",
                "",
            ]

        if ch_terms:
            out += [f"## 本章核心术语与学者速查（{len(ch_terms)} 条）", "", "| 编号 | 术语/学说 | 页码 | 核心定义 | 辨析要点 |", "|---|---|---|---|---|"]
            for t in ch_terms:
                out.append(f"| {t['id']} | **{t['term']}**（{t['en_or_alias']}） | p.{t['book_pages']} | {t['definition']} | {t['distinction']} |")
            out.append("")

        if ch_corrs:
            out += [f"## 本章高频纠错（{len(ch_corrs)} 条）", ""]
            for e in ch_corrs:
                out.append(f"- **{e['id']} {e['title']}**（{e['textbook_rule']}）：误区——{e['misconception']} 纠正——{e['correction']}")
            out.append("")

        if ch.get("reflection_questions"):
            out += ["## 本章原书思考题（2025年版）", ""]
            for rq in ch["reflection_questions"]:
                out.append(f"- {rq}")
            out.append("")

        (CH_DIR / CH_FILENAMES[cnum]).write_text("\n".join(out), encoding="utf-8")

    # 3. references/corrections.md (50 corrections)
    clines = ["# 《自然辩证法概论（2025年版）》50 条高频易混点与纠错手册", ""]
    for ch in cur["chapters"]:
        cnum = ch["chapter"]
        sub = [e for e in corrs if e["chapter"] == cnum]
        if not sub:
            continue
        clines += [f"## {ch['name']}", ""]
        for e in sub:
            clines += [
                f"### {e['id']}　{e['title']}（{e['section']}）",
                f"- **典型误区**：{e['misconception']}",
                f"- **正确口径**：{e['correction']}",
                f"- **教材依据**：{e['textbook_rule']}｜**关联知识**：`{', '.join(e['related_knowledge'])}`",
                "",
            ]
    (REF_DIR / "corrections.md").write_text("\n".join(clines), encoding="utf-8")

    # 4. references/tutoring-cases.md (16 four-step tutoring cases)
    tlines = ["# 学生错解四步答疑实录（全章 16 组）", "", "每组实录均遵循“肯定正确要点→定位首个偏差→还原教材逻辑与示范改写→变情境追问”四步法。", ""]
    for tc in tcs:
        tlines += [
            f"## {tc['id']}　{tc['topic']}（第 {tc['chapter']} 章 {tc['section']} · p.{tc['pages']}）",
            f"- **原题**：{tc['prompt']}",
            f"- **{tc['student']}**",
            f"- **首个核心偏差**：{tc['first_error']}",
            f"- **四步答疑讲评**：{tc['reply']}",
            f"- **规范示范答案**：{tc['answer']}",
            f"- **分项评分点**：{'；'.join(tc['rubric'])}",
            f"- **等价认可**：{tc['equivalent']}",
            f"- **{tc['variation']}**",
            "",
        ]
    (REF_DIR / "tutoring-cases.md").write_text("\n".join(tlines), encoding="utf-8")

    # 5. references/interview-guide.md (42 zh/en seminar & oral Q&A)
    ilines = ["# 课堂研讨、答辩追问与中英文科技哲学口试手册（42 题）", ""]
    for lang, label in [("zh", "一、中文课堂研讨与答辩追问（30 题）"), ("en", "二、英文科技哲学与伦理交流问答（12 题）")]:
        ilines += [f"## {label}", ""]
        for iq in [x for x in iqs if x["lang"] == lang]:
            ilines += [
                f"### {iq['id']}　{iq['topic']}（CH{iq['chapter']}）",
                f"- **问题**：{iq['question']}",
                f"- **口述示范**：{iq['oral_answer']}",
                f"- **核心要点**：{'；'.join(iq['key_points'])}",
                f"- **进阶追问**：{'；'.join(iq['follow_ups'])}",
                f"- **关联知识**：`{', '.join(iq['cross_link'])}`",
                "",
            ]
    (REF_DIR / "interview-guide.md").write_text("\n".join(ilines), encoding="utf-8")

    # 6. references/practice.md (22 textbook reflections + 4 engineering/seminar practice questions)
    plines = [
        "# 全书 22 道原书思考题精解与工科课程讨论专题",
        "",
        "完整收录《自然辩证法概论（2025年版）》第一至五章全部 22 道章末思考题规范解答与分步采分点，以及结合高校工科（含车辆工程）课堂研讨设计的 4 道专题实战题。",
        "",
        "## 一、全书 22 道原书思考题精解（R01–R22）",
        "",
    ]
    for q in [x for x in qs if x["use"] == "textbook_reflection"]:
        plines += [
            f"### {q['id']}　{q['title']}（{q['points']} 分 · p.{q['book_pages']}）",
            f"**题干**：{q['prompt']}",
            "",
            "**参考答案与采分点**：",
        ]
        for st in q["answer_steps"]:
            plines.append(f"- {st}")
        plines += [f"- *评分提示*：{q['grading_notes']}｜关联知识：`{', '.join(q['knowledge'])}`", ""]

    plines += ["## 二、课堂讨论与工科跨学科专题（Q027–Q030）", ""]
    for q in [x for x in qs if x["use"] == "practice"]:
        plines += [
            f"### {q['id']}　{q['title']}（{q['points']} 分 · p.{q['book_pages']}）",
            f"**题干**：{q['prompt']}",
            "",
            "**参考答案与采分点**：",
        ]
        for st in q["answer_steps"]:
            plines.append(f"- {st}")
        plines += [f"- *评分提示*：{q['grading_notes']}｜关联知识：`{', '.join(q['knowledge'])}`", ""]
    (REF_DIR / "practice.md").write_text("\n".join(plines), encoding="utf-8")

    # 7. Three zero-overlap 100-point mock papers
    paper_files = {
        "闭卷期末A": "mock-paper-a.md",
        "开卷论析B": "mock-paper-b.md",
        "专题冲刺C": "mock-paper-c.md",
    }
    for pname, fname in paper_files.items():
        p = bp["model_papers"][pname]
        ml = [
            f"# {p['title']}",
            "",
            f"考试形式：{p['mode']}　｜　考试时间：{p['minutes']} 分钟　｜　满分：{p['total_points']} 分",
            "",
            "---",
            "",
            "## 学生卷面",
            "",
        ]
        qno = 1
        for sec in p["sections"]:
            ml += [f"### {sec['name']}", ""]
            for qid in sec["question_ids"]:
                q = q_by_id[qid]
                ml += [f"**{qno}.（{q['points']} 分）** {q['prompt']}", ""]
                qno += 1

        ml += ["---", "", "## 教师参考答案与分步评分标准", ""]
        qno = 1
        for sec in p["sections"]:
            ml += [f"### {sec['name']}", ""]
            for qid in sec["question_ids"]:
                q = q_by_id[qid]
                ml += [f"#### 第 {qno} 题（`{qid}` · {q['points']} 分 · 2025版 p.{q['book_pages']}）", ""]
                for st in q["answer_steps"]:
                    ml.append(f"- {st}")
                ml += [
                    f"- **评分分配**：`{q['marking']}`　｜　**评分说明**：{q['grading_notes']}　｜　**关联知识**：`{', '.join(q['knowledge'])}`",
                    "",
                ]
                qno += 1
        (REF_DIR / fname).write_text("\n".join(ml), encoding="utf-8")

    print("Generated all references/ markdown manuals and mock papers successfully!")


if __name__ == "__main__":
    generate_all()
