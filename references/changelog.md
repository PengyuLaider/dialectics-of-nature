# 版本更新记录（Changelog）

## v1.1.0（2026-12-30）— 完全体升级

- **目录二级目 100% 独立覆盖**：新增 10 条细粒度知识卡（`K03-015`–`K03-019`、`K04-012`–`K04-013`、`K05-014`–`K05-016`），使全书 54/54 个目录二级目 100% 拥有独立知识卡（总计 85 条）。
- **新增权威引文库与高频对比表**：
  - `database/quotes.json`（51 条 2025 版精确页码原书引文）与 CLI `knowledge.py quotes`；
  - `database/comparisons.json`（10 张高频横向对比矩阵）与 CLI `knowledge.py compare`；
  - 生成同步参考手册 [references/quotes-and-comparisons.md](quotes-and-comparisons.md)。
- **补全研究生课堂讨论题库与口试案例**：
  - 题库扩充至 60 题（22 道原书思考题 + 12 道完整研究生课堂讨论专题 + 3 套零重合 100 分模拟卷）；
  - 四步答疑实录增至 18 组（新增技术发明/创新混同与三阶段命题张冠李戴）；
  - 中英文课堂研讨与口试问答扩充至 48 题（33 中文 + 15 英文）。
- **新增六大专项训练模式**：`knowledge.py drill --action` 支持 `知识抽背 / 概念默写 / 辨析纠错 / 思考题 / 讨论专题 / 口试演练`。
- **新增 6 张高清学术知识图解**：`assets/fig01-nature-evolution.png` 至 `assets/fig06-system-overview.png`，由 `scripts/generate_diagrams.py` 2× 超采样生成，逐图视觉核验并自动嵌入分章手册与总目录。
- **新增一键导出 A4 纯黑打印风《速查复习手册.docx》**：`scripts/export_handbook.py` 支持 `full`（全量）与 `compact`（考场精简）双模式，零第三方依赖。
- **补齐工程配套与回归验证**：新增 `安装与使用.md`、`references/maintenance.md`、`tests/representative_cases.json`（12 组端到端代表性回归用例），升级 `scripts/verify_package.py` 覆盖 54/54 目录完整性、图解校验、速查手册导出与回归断言。

## v1.0.0（2026-12-28）— 首发版本

- 基于《自然辩证法概论（2025年版）》（第 4 版，高等教育出版社，ISBN 978-7-04-065175-1）构建 SQLite + JSON 离线双轨知识库。
- 上线 75 条知识卡、85 条术语、50 条纠错、52 道题库（含全书 22 道原书思考题与 3 套零重合 100 分模拟卷）、16 组四步答疑、42 道中英文口试问答。
- 上线 `knowledge.py` 统一 CLI、`exam_docx.py` / `export_exam.py` / `check_exam_pair.py` 零依赖 Word 导出与同源联校引擎。
- 对标系列风格制作双版响应式深青暗调封面（`docs/assets/cover.jpg` 与 `cover-compact.jpg`）并发布至 GitHub。
