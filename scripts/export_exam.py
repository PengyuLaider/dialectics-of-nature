# -*- coding: utf-8 -*-
"""一键将内置三套模拟卷（闭卷期末A / 开卷论析B / 专题冲刺C）或自定义 JSON 导出为真题风 Word (.docx) 学生卷与参考答案，并自动运行联校。"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import check_exam_pair
import knowledge
from exam_docx import DialecticsExamDocx

_SUB_RE = re.compile(r"^[（(]\d+[）)]")
_TBL_SEP_RE = re.compile(r"^\|[-:| \t]+\|$")


def split_prompt(prompt: str):
    lines = [ln.strip() for ln in prompt.strip().splitlines() if ln.strip()]
    stem_parts, table_rows, subs = [], [], []
    for ln in lines:
        if ln.startswith("|") and ln.endswith("|"):
            if not _TBL_SEP_RE.match(ln):
                table_rows.append([c.strip() for c in ln.strip("|").split("|")])
        elif _SUB_RE.match(ln):
            subs.append(ln)
        elif not subs:
            stem_parts.append(ln)
        else:
            subs[-1] = subs[-1] + " " + ln
    return stem_parts, table_rows, subs


def export_paper(payload: dict, *, tag: str, out_dir: Path, body_font: str = "宋体", student_blanks: bool = True):
    out_dir.mkdir(parents=True, exist_ok=True)
    stu = DialecticsExamDocx(body_font=body_font)
    tea = DialecticsExamDocx(body_font=body_font)

    title = payload["title"]
    mode = payload.get("mode", "闭卷")
    minutes = payload.get("minutes", 120)
    total = payload["total_points"]
    stu.add_title(title, "考试时间：{} 分钟　　满分：{} 分　　{}".format(minutes, total, mode))
    tea.add_title(title + "参考答案与评分标准", "满分：{} 分　　基准：2025年版马工程教材".format(total))

    qno = 1
    for sec in payload["sections"]:
        stu.add_section_heading(sec["name"])
        tea.add_section_heading(sec["name"])
        for q in sec["questions"]:
            stem_parts, table_rows, subs = split_prompt(q["prompt"])
            first_stem = stem_parts[0] if stem_parts else ""
            q_head = "{}.（{} 分）{}".format(qno, q["points"], first_stem)
            stu.add_question(q_head, keep_next=bool(table_rows or len(stem_parts) > 1 or subs))
            tea.add_question(q_head, keep_next=bool(table_rows or len(stem_parts) > 1 or subs))

            for extra_line in stem_parts[1:]:
                stu.add_body(extra_line, indent=True)
                tea.add_body(extra_line, indent=True)
            if table_rows:
                stu.add_table(table_rows)
                tea.add_table(table_rows)
            for sub_ln in subs:
                stu.add_subquestion(sub_ln)
                tea.add_subquestion(sub_ln)

            if student_blanks:
                blanks = 2 if q["points"] <= 5 else (4 if q["points"] <= 10 else 6)
                stu.add_blank_lines(blanks)

            # Teacher answers
            tea.add_body("【参考答案与评分要点】", indent=False, bold=True)
            for st in q.get("answer_steps", []):
                tea.add_body(st, indent=True)
            meta_bits = []
            if q.get("marking"):
                meta_bits.append("分步分值：" + str(q["marking"]))
            if q.get("book_pages"):
                meta_bits.append("2025版页码：p." + str(q["book_pages"]))
            if q.get("grading_notes"):
                meta_bits.append("阅卷提示：" + str(q["grading_notes"]))
            if meta_bits:
                tea.add_body("　｜　".join(meta_bits), indent=True)

            qno += 1

    stu_path = out_dir / "{}_学生卷.docx".format(tag)
    tea_path = out_dir / "{}_参考答案.docx".format(tag)
    stu.save(stu_path)
    tea.save(tea_path)

    pair_report = check_exam_pair.check_pair(stu_path, tea_path)
    if not pair_report["passed"]:
        raise RuntimeError("Word 题答联校失败：" + "; ".join(pair_report["issues"]))
    return {"student_docx": str(stu_path), "answer_docx": str(tea_path), "pair_check": pair_report}


def main():
    p = argparse.ArgumentParser(description="导出真题风 Word (.docx) 学生卷与参考答案")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--paper", type=str, choices=["闭卷期末A", "开卷论析B", "专题冲刺C"])
    g.add_argument("--json", type=str, help="自定义试卷 JSON 路径")
    p.add_argument("--out-dir", type=str, default="./output")
    p.add_argument("--font", type=str, default="宋体", choices=["宋体", "楷体", "仿宋"])
    p.add_argument("--no-blanks", action="store_true", help="学生卷不预留答题空行")
    args = p.parse_args()

    if args.paper:
        payload = knowledge.build_paper_payload(args.paper)
        tag = args.paper
    else:
        jp = Path(args.json)
        payload = json.loads(jp.read_text(encoding="utf-8-sig"))
        tag = jp.stem

    res = export_paper(payload, tag=tag, out_dir=Path(args.out_dir), body_font=args.font, student_blanks=not args.no_blanks)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
