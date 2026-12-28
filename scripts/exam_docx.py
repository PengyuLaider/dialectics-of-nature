# -*- coding: utf-8 -*-
"""《自然辩证法概论（2025年版）》真题风 Word (.docx) 试卷排版引擎（零第三方依赖，Python 3.7+ 标准库）。

版面规范（对齐高校硕士思政课程正式打印卷）：
- A4 纸张（11906×16838 twips），边距 2.54 cm（1440 twips）；
- 纯黑打印风（#000000），无彩框无多余页眉，底部居中页码；
- 内置 Heading2（分部大题）、Heading3（题干）、Heading4（小问）大纲级别，支持 check_exam_pair.py 同源联校；
- 支持 Markdown 加粗（**...**）与三线学术表。
"""
from __future__ import annotations

import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_BOLD_RE = re.compile(r"(\*\*[^*\n]+\*\*)")


def _xml_run(text: str, *, sz: int = 21, bold: bool = False, east_asia: str = "宋体", ascii_font: str = "Times New Roman") -> str:
    if not text:
        return ""
    rpr = [
        '<w:rFonts w:ascii="{0}" w:hAnsi="{0}" w:eastAsia="{1}" w:cs="{0}"/>'.format(ascii_font, east_asia),
        '<w:color w:val="000000"/>',
        '<w:sz w:val="{0}"/><w:szCs w:val="{0}"/>'.format(sz),
    ]
    if bold:
        rpr.append("<w:b/><w:bCs/>")
    return '<w:r><w:rPr>{0}</w:rPr><w:t xml:space="preserve">{1}</w:t></w:r>'.format("".join(rpr), escape(text))


def _rich_runs(text: str, *, sz: int = 21, bold: bool = False, east_asia: str = "宋体") -> str:
    out = []
    for part in _BOLD_RE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            out.append(_xml_run(part[2:-2], sz=sz, bold=True, east_asia=east_asia))
        else:
            out.append(_xml_run(part, sz=sz, bold=bold, east_asia=east_asia))
    return "".join(out)


class DialecticsExamDocx:
    def __init__(self, body_font: str = "宋体"):
        self.body_font = body_font
        self.body_items = []

    def _add_p(self, runs_xml: str, *, align: str = "left", before: int = 60, after: int = 60,
               line: int = 420, first_line: int = 0, style: str = "", keep_next: bool = False):
        ppr = []
        if style:
            ppr.append('<w:pStyle w:val="{0}"/>'.format(style))
        if keep_next:
            ppr.append("<w:keepNext/>")
        if align != "left":
            ppr.append('<w:jc w:val="{0}"/>'.format(align))
        ppr.append('<w:spacing w:before="{0}" w:after="{1}" w:line="{2}" w:lineRule="atLeast"/>'.format(before, after, line))
        if first_line:
            ppr.append('<w:ind w:firstLine="{0}"/>'.format(first_line))
        self.body_items.append("<w:p><w:pPr>{0}</w:pPr>{1}</w:p>".format("".join(ppr), runs_xml))

    def add_title(self, title: str, subtitle: str):
        self._add_p(_xml_run(title, sz=36, bold=True, east_asia="华文新魏"), align="center", before=0, after=120, line=480)
        self._add_p(_xml_run(subtitle, sz=21, bold=False, east_asia=self.body_font), align="center", before=0, after=180, line=400)

    def add_section_heading(self, text: str):
        self._add_p(_xml_run(text, sz=28, bold=True, east_asia=self.body_font),
                    before=220, after=100, line=440, style="Heading2", keep_next=True)

    def add_question(self, text: str, *, keep_next: bool = False):
        self._add_p(_rich_runs(text, sz=21, bold=False, east_asia=self.body_font),
                    before=120, after=60, line=420, style="Heading3", keep_next=keep_next)

    def add_subquestion(self, text: str):
        self._add_p(_rich_runs(text, sz=21, bold=False, east_asia=self.body_font),
                    before=40, after=40, line=420, first_line=420, style="Heading4")

    def add_body(self, text: str, *, indent: bool = True, bold: bool = False):
        self._add_p(_rich_runs(text, sz=21, bold=bold, east_asia=self.body_font),
                    before=40, after=50, line=420, first_line=420 if indent else 0)

    def add_blank_lines(self, count: int = 3):
        for _ in range(count):
            self._add_p(_xml_run(" ", sz=21, east_asia=self.body_font), before=20, after=20, line=420)

    def add_table(self, rows):
        if not rows:
            return
        ncols = max(len(r) for r in rows)
        col_w = int(9026 / max(ncols, 1))
        tr_xml = []
        for ridx, row in enumerate(rows):
            is_head = ridx == 0
            is_last = ridx == len(rows) - 1
            tc_xml = []
            for cidx in range(ncols):
                val = row[cidx] if cidx < len(row) else ""
                borders = ['<w:left w:val="none"/>', '<w:right w:val="none"/>']
                if is_head:
                    borders.append('<w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>')
                    borders.append('<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>')
                elif is_last:
                    borders.append('<w:top w:val="none"/>')
                    borders.append('<w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>')
                else:
                    borders.append('<w:top w:val="none"/>')
                    borders.append('<w:bottom w:val="none"/>')
                tc_xml.append(
                    '<w:tc><w:tcPr><w:tcW w:w="{0}" w:type="dxa"/><w:tcBorders>{1}</w:tcBorders></w:tcPr>'
                    '<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:before="40" w:after="40" w:line="320" w:lineRule="atLeast"/></w:pPr>{2}</w:p></w:tc>'
                    .format(col_w, "".join(borders), _rich_runs(val, sz=19, bold=is_head, east_asia=self.body_font))
                )
            tr_xml.append("<w:tr>" + "".join(tc_xml) + "</w:tr>")
        self.body_items.append(
            '<w:tbl><w:tblPr><w:tblW w:w="9026" w:type="dxa"/><w:jc w:val="center"/></w:tblPr>'
            + "".join(tr_xml) + "</w:tbl>"
        )

    def save(self, out_path: Path):
        out_path = Path(out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        sect_pr = (
            '<w:sectPr>'
            '<w:footerReference w:type="default" r:id="rId1"/>'
            '<w:pgSz w:w="11906" w:h="16838"/>'
            '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/>'
            '</w:sectPr>'
        )
        document_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<w:body>' + "".join(self.body_items) + sect_pr + '</w:body></w:document>'
        )
        styles_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>'
            '<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:pPr><w:outlineLvl w:val="1"/></w:pPr></w:style>'
            '<w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:pPr><w:outlineLvl w:val="2"/></w:pPr></w:style>'
            '<w:style w:type="paragraph" w:styleId="Heading4"><w:name w:val="heading 4"/><w:pPr><w:outlineLvl w:val="3"/></w:pPr></w:style>'
            '</w:styles>'
        )
        footer_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:p><w:pPr><w:jc w:val="center"/></w:pPr>'
            '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="18"/></w:rPr>'
            '<w:fldChar w:fldCharType="begin"/></w:r>'
            '<w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
            '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="18"/></w:rPr><w:t>1</w:t></w:r>'
            '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>'
        )
        content_types = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
            '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
            '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
            '</Types>'
        )
        root_rels = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
            '</Relationships>'
        )
        doc_rels = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
            '</Relationships>'
        )
        with zipfile.ZipFile(str(out_path), "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", content_types.encode("utf-8"))
            zf.writestr("_rels/.rels", root_rels.encode("utf-8"))
            zf.writestr("word/_rels/document.xml.rels", doc_rels.encode("utf-8"))
            zf.writestr("word/styles.xml", styles_xml.encode("utf-8"))
            zf.writestr("word/footer1.xml", footer_xml.encode("utf-8"))
            zf.writestr("word/document.xml", document_xml.encode("utf-8"))
