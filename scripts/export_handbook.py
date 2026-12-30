# -*- coding: utf-8 -*-
"""一键导出《自然辩证法概论（2025年版）》A4 纯黑打印风期末/开卷速查复习手册 (.docx)。

零第三方依赖（仅 Python 3.7+ 标准库），复用 exam_docx.py 学术排版引擎，支持按需导出完整版或精简考场版。
"""
from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

SKILL_ROOT = Path(__file__).resolve().parents[1]
DB_DIR = SKILL_ROOT / "database"
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from exam_docx import DialecticsExamDocx, W_NS


def load(name: str):
    return json.loads((DB_DIR / name).read_text(encoding="utf-8-sig"))


def export_handbook(out_path: Path, *, mode: str = "full", body_font: str = "宋体"):
    cur = load("curriculum.json")
    terms = load("terms.json")
    corrs = load("corrections.json")
    quotes = load("quotes.json")
    cmps = load("comparisons.json")
    qs = load("question_bank.json")

    doc = DialecticsExamDocx(body_font=body_font)
    title_suffix = "全量速查复习手册" if mode == "full" else "考场精简速查手册"
    doc.add_title(
        "《自然辩证法概论（2025年版）》" + title_suffix,
        "基准：马工程重点教材第4版（高等教育出版社，2025年7月）　｜　纯黑双面打印版",
    )

    # Part 1: 2025 edition chapter overview table
    doc.add_section_heading("一、2025年版全书框架与章节速览")
    ch_rows = [["章次", "章节名称", "印刷页码", "核心主旨"]]
    for ch in cur["chapters"]:
        ch_rows.append([ch["code"], ch["name"], "p." + ch["pages"], ch["summary"]])
    doc.add_table(ch_rows)

    # Part 2: 10 High-frequency comparison tables
    doc.add_section_heading("二、十大高频横向对比表（辨析与论述核心抓手）")
    for cmp in cmps:
        doc.add_question("{}　{}（p.{}）".format(cmp["id"], cmp["title"], cmp["book_pages"]), keep_next=True)
        doc.add_table([cmp["columns"]] + cmp["rows"])
        doc.add_body("**记忆要点**：" + cmp["takeaway"], indent=True)

    # Part 3: 50 High-frequency corrections
    doc.add_section_heading("三、50 条高频易混点与概念纠错红线")
    for e in corrs:
        doc.add_body(
            "**{}（CH{} · {}）** 误区：{} → **正确口径**：{}（{}）".format(
                e["id"], e["chapter"], e["title"], e["misconception"], e["correction"], e["textbook_rule"]
            ),
            indent=False,
        )

    # Part 4: 51 Authoritative textbook quotes
    doc.add_section_heading("四、51 条原书精准引文库（写作与材料题高分作证）")
    q_rows = [["编号", "出处/人物", "2025版页码", "权威原句与考场用法"]]
    for qt in quotes:
        q_rows.append([qt["id"], qt["speaker"], "p." + qt["book_pages"], "“{}”【用法：{}】".format(qt["quote"], qt["exam_usage"])])
    doc.add_table(q_rows)

    # Part 5: 85 Core Terms (included in full mode)
    if mode == "full":
        doc.add_section_heading("五、85 条核心概念与中西方学者速查")
        t_rows = [["编号", "术语/学说", "页码", "核心定义与辨析红线"]]
        for t in terms:
            t_rows.append([
                t["id"],
                "{}（{}）".format(t["term"], t["en_or_alias"]),
                "p." + t["book_pages"],
                "{}【辨析】{}".format(t["definition"], t["distinction"]),
            ])
        doc.add_table(t_rows)

    # Part 6: 22 Textbook Reflections + 12 Seminar Topics key outlines
    sec_num = "六" if mode == "full" else "五"
    doc.add_section_heading("{}、全书 22 道原书思考题与 12 道课程讨论精要".format(sec_num))
    for q in [x for x in qs if x["use"] in ("textbook_reflection", "practice")]:
        doc.add_question("{}（p.{} · {}分）{}".format(q["id"], q["book_pages"], q["points"], q["prompt"]), keep_next=True)
        for st in q["answer_steps"]:
            doc.add_body(st, indent=True)

    # Part 7: 8 Cross-chapter synthesis routes
    sec_num2 = "七" if mode == "full" else "六"
    doc.add_section_heading("{}、八条跨章综合论述主线".format(sec_num2))
    for r in cur["routes"]:
        doc.add_body("**{}　{}**（涉及章：{}）：{}".format(r["id"], r["name"], ", ".join(str(x) for x in r["chapters"]), r["reason"]), indent=False)

    doc.save(out_path)

    # Quick XML sanity check
    with zipfile.ZipFile(str(out_path), "r") as zf:
        root = ET.fromstring(zf.read("word/document.xml"))
        p_count = len(root.findall(".//{{{0}}}p".format(W_NS)))
        t_count = len(root.findall(".//{{{0}}}tbl".format(W_NS)))

    return {
        "handbook_docx": str(out_path),
        "mode": mode,
        "paragraphs": p_count,
        "tables": t_count,
        "bytes": out_path.stat().st_size,
    }


def main():
    p = argparse.ArgumentParser(description="导出《自然辩证法概论（2025年版）》可打印 Word 速查复习手册")
    p.add_argument("--out", type=str, default="./output/自然辩证法2025版_速查复习手册.docx")
    p.add_argument("--mode", type=str, default="full", choices=["full", "compact"])
    p.add_argument("--font", type=str, default="宋体", choices=["宋体", "楷体", "仿宋"])
    args = p.parse_args()
    res = export_handbook(Path(args.out), mode=args.mode, body_font=args.font)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
