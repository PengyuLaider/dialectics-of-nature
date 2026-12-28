# -*- coding: utf-8 -*-
"""只读联校学生卷 .docx 与参考答案 .docx 的大纲级别、题号、分值与文本洁净度。"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
Q_HEAD_RE = re.compile(r"^(\d+)[.．、]\s*[（(]\s*(\d+(?:\.\d+)?)\s*分\s*[）)]")
SUB_RE = re.compile(r"^[（(](\d+)[）)]")


def parse_docx(path: Path) -> dict:
    with zipfile.ZipFile(str(path), "r") as zf:
        root = ET.fromstring(zf.read("word/document.xml"))
    sections = []
    questions = []
    dirty_tokens = []
    for p in root.findall(".//{{{0}}}p".format(W_NS)):
        ppr = p.find("{{{0}}}pPr".format(W_NS))
        style = ""
        if ppr is not None:
            ps = ppr.find("{{{0}}}pStyle".format(W_NS))
            if ps is not None:
                style = ps.attrib.get("{{{0}}}val".format(W_NS), "")
        text = "".join(t.text or "" for t in p.findall(".//{{{0}}}t".format(W_NS))).strip()
        if not text:
            continue
        if re.search(r"\*\*|\$\$|TODO|待补", text):
            dirty_tokens.append(text[:60])
        if style == "Heading2":
            sections.append(text)
        elif style == "Heading3":
            m = Q_HEAD_RE.match(text)
            questions.append({
                "qno": int(m.group(1)) if m else None,
                "points": float(m.group(2)) if m else None,
                "head": text[:80],
                "subs": [],
            })
        elif style == "Heading4" and questions:
            sm = SUB_RE.match(text)
            if sm:
                questions[-1]["subs"].append(int(sm.group(1)))
    return {"sections": sections, "questions": questions, "dirty_tokens": dirty_tokens}


def check_pair(student_docx: Path, answer_docx: Path) -> dict:
    s = parse_docx(student_docx)
    a = parse_docx(answer_docx)
    issues = []
    if s["sections"] != a["sections"]:
        issues.append("分部大题（Heading2）不一致：学生卷={} vs 答案卷={}".format(s["sections"], a["sections"]))
    if len(s["questions"]) != len(a["questions"]):
        issues.append("大题数量不一致：学生卷 {} 题 vs 答案卷 {} 题".format(len(s["questions"]), len(a["questions"])))
    else:
        for sq, aq in zip(s["questions"], a["questions"]):
            if sq["qno"] != aq["qno"] or sq["points"] != aq["points"]:
                issues.append("题号或分值不一致：学生卷({},{}) vs 答案卷({},{})".format(sq["qno"], sq["points"], aq["qno"], aq["points"]))
            if sq["subs"] != aq["subs"]:
                issues.append("第 {} 题小问编号不一致：学生卷 {} vs 答案卷 {}".format(sq["qno"], sq["subs"], aq["subs"]))
    if s["dirty_tokens"]:
        issues.append("学生卷含未清理标记：" + "; ".join(s["dirty_tokens"][:3]))
    if a["dirty_tokens"]:
        issues.append("答案卷含未清理标记：" + "; ".join(a["dirty_tokens"][:3]))

    total_pts = sum(q["points"] or 0 for q in s["questions"])
    return {
        "student_docx": str(student_docx),
        "answer_docx": str(answer_docx),
        "section_count": len(s["sections"]),
        "question_count": len(s["questions"]),
        "total_points": int(total_pts) if float(total_pts).is_integer() else total_pts,
        "passed": len(issues) == 0,
        "issues": issues,
    }


def main():
    p = argparse.ArgumentParser(description="联校学生卷与参考答案 Word (.docx)")
    p.add_argument("student_docx", type=str)
    p.add_argument("answer_docx", type=str)
    args = p.parse_args()
    res = check_pair(Path(args.student_docx), Path(args.answer_docx))
    print(json.dumps(res, ensure_ascii=False, indent=2))
    if not res["passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
