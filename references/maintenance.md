# 维护与更新规范

本文件约定修订《自然辩证法概论（2025年版）》Skill 数据、脚本、图解与参考手册的标准操作流程，确保双轨数据库、文档与 GitHub 仓库持续保持单一事实源。

## 一、单一事实源（Single Source of Truth）

1. **核心数据层**：`database/*.json`（10 份结构化 JSON）为唯一手工维护源。切勿直接修改 `database/knowledge.sqlite3` 或自动生成的 `references/chapters/*.md`。
2. **确定性重建顺序**：每次增删或修改任何 JSON 数据后，按固定顺序执行以下 3 条命令：
   ```bash
   python scripts/build_db.py
   python scripts/generate_references.py
   python scripts/verify_package.py
   ```
3. **学术图解重建**：修改 `scripts/generate_diagrams.py` 后重新运行生成 `assets/fig01`–`fig06.png`，必须人工打开核对无文字重叠、无截断后再提交。

## 二、内容增补口径要求

- **教材权威性**：新增知识卡、术语、纠错与引文必须核对 2025 版（第 4 版）印刷页码；若引入其他教材或专业课程案例，须在 `conditions` 或 `grading_notes` 中显式注明“课程应用拓展”。
- **三套模卷零重合红线**：`exam_a`、`exam_b`、`exam_c` 对应的题目编号严禁跨卷复用，且每套总分与各题 `sum(marking) == points` 必须严格成立。
- **隐私与版权红线**：严禁向仓库写入教材整页扫描图、PDF 原文件、本机绝对路径（含盘符或用户目录名）、个人联系邮箱或 API 令牌；`scripts/verify_package.py` 会对此强制扫描。

## 三、回归测试与发布检查

- 任何重大规则或概念纠错调整后，同步在 `tests/representative_cases.json` 追加一条回归用例，避免后续修改回退。
- 同步至 GitHub 前，确保 `scripts/verify_package.py` 在目标 Python 环境下全部 `passed: true`，并同步更新 `references/changelog.md` 与 `README.md` 统计数字。
