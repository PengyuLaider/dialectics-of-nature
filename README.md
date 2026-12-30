<picture>
  <source media="(max-width: 600px)" srcset="docs/assets/cover-compact.jpg">
  <img src="docs/assets/cover.jpg" alt="自然辩证法 · 2025年版课程答疑、辨析、命题与解析" width="100%">
</picture>

**自然辩证法概论（2025年版）Skill** 面向高校硕士研究生与思政/工科教师，基于马克思主义理论研究和建设工程重点教材《自然辩证法概论（2025年版）》（第 4 版，高等教育出版社，2025 年 7 月，ISBN 978-7-04-065175-1），提供离线双轨知识库检索、六模式分级抽背、学生错解四步答疑、原书精准引文与对比表速查、三套零重合 100 分 Word 模拟卷导出及 A4 纯黑打印风速查复习手册导出。

**v1.1.0**　实现 2025 版全书 **54/54 个目录二级目 100% 独立建卡**（85 条精讲知识卡），新增 **51 条原书权威引文库**、**10 大高频横向对比表**、**12 道研究生课堂讨论专题**、**6 张高清学术知识图解**、**六模式专项抽背（`drill --action`）**与 **Word 速查复习手册一键导出（`export_handbook.py`）**。

[快速开始](#快速开始) · [场景导航](#场景导航) · [全景图解](#全景图解) · [使用示例](#使用示例) · [资料与依据](#资料与依据) · [仓库结构](#仓库结构) · [验证](#验证)

## 场景导航

| 使用场景 | 推荐入口 | 对应命令 / 手册 |
| --- | --- | --- |
| 分章复习与抽背 | [全书知识总目录](references/knowledge.md) · [安装与使用](安装与使用.md) | `knowledge.py outline` · `drill --action 知识抽背 --student` |
| 术语、引文与对比 | [51 条精准引文与 10 大对比表](references/quotes-and-comparisons.md) | `knowledge.py terms` · `quotes` · `compare` |
| 错题纠偏与批改 | [50 条纠错手册](references/corrections.md) · [18 组四步答疑实录](references/tutoring-cases.md) | `knowledge.py teaching --view 答疑` · `get Q015 --grade` |
| 思考题与课堂讨论 | [22 原书思考题与 12 讨论专题](references/practice.md) · [48 题中英文口试](references/interview-guide.md) | `knowledge.py questions --use practice` · `interview` |
| 模拟命题与 Word 导出 | [闭卷 A](references/mock-paper-a.md) · [开卷 B](references/mock-paper-b.md) · [冲刺 C](references/mock-paper-c.md) | `export_exam.py --paper 开卷论析B` · `check_exam_pair.py` |
| 考前打印速查册 | [数据库与 CLI 说明](references/database.md) · [风格宪章](references/style-guide.md) | `export_handbook.py --mode full\|compact` |

## 全景图解

![《自然辩证法概论（2025年版）》全书五大板块与八条跨章路径全景](assets/fig06-system-overview.png)

> 其余 5 张高清分章图解位于 `assets/`：[图 1 自然观演进与三大当代形态](assets/fig01-nature-evolution.png) · [图 2 科技体系结构与三级跳](assets/fig02-scitech-structure.png) · [图 3 方法论四维协同矩阵](assets/fig03-methodology-matrix.png) · [图 4 社会运行与风险民主治理闭环](assets/fig04-sts-governance.png) · [图 5 中国马克思主义科技观三阶段跃迁](assets/fig05-china-scitech-timeline.png)。

## 快速开始

本 Skill 零第三方依赖，仅需 Python 3.7+ 标准库与内置 `sqlite3`，支持完全离线运行。将整个 `dialectics-of-nature` 文件夹放入 Codex / Antigravity 的个人 `skills` 目录后即可自动发现或通过 `$dialectics-of-nature` 调用：

```bash
# 1. 查看全书目录与知识库统计
python scripts/knowledge.py outline
python scripts/knowledge.py stats

# 2. 检索 2025 版知识卡、精准引文与横向对比表
python scripts/knowledge.py search "科学例外论"
python scripts/knowledge.py quotes "诚实代理人"
python scripts/knowledge.py compare CMP03

# 3. 六大模式遮答抽背（知识抽背 / 概念默写 / 辨析纠错 / 思考题 / 讨论专题 / 口试演练）
python scripts/knowledge.py drill --chapter 5 --action 知识抽背 --level 必背 --student --limit 5
python scripts/knowledge.py drill --chapter 2 --action 讨论专题 --student --limit 4

# 4. 一键导出 A4 纯黑打印风 Word 模拟卷（自动联校）与速查复习手册
python scripts/export_exam.py --paper 闭卷期末A --out-dir ./output
python scripts/export_exam.py --paper 开卷论析B --out-dir ./output
python scripts/export_exam.py --paper 专题冲刺C --out-dir ./output
python scripts/export_handbook.py --mode full --out ./output/自然辩证法2025版_全量速查手册.docx
```

## 使用示例

### 1. 分节遮答抽背与变情境追问

```bash
python scripts/knowledge.py review --chapter 1 --section 1.2 --student
# 学生作答后核对参考要点并追问变情境应用：
python scripts/knowledge.py get K01-010
python scripts/knowledge.py review --id K01-010 --follow-only
```

### 2. 学生错解四步答疑与分项核分

```bash
python scripts/knowledge.py teaching "观察渗透理论" --view 答疑
python scripts/knowledge.py get Q015 --grade 8 9
```

严格遵循“肯定合理要点 → 定位首个偏差 → 还原 2025 版教材逻辑示范改写 → 换情境追问”四步法。

### 3. 开卷材料题组卷与可打印速查手册导出

```bash
python scripts/export_exam.py --paper 开卷论析B --out-dir ./output
python scripts/check_exam_pair.py ./output/开卷论析B_学生卷.docx ./output/开卷论析B_参考答案.docx
python scripts/export_handbook.py --mode compact --out ./output/自然辩证法2025版_考场精简手册.docx
```

## 资料与依据

- **权威教材基准**：本书编写组：《自然辩证法概论（2025年版）》（马克思主义理论研究和建设工程重点教材，第 4 版），高等教育出版社，2025 年 7 月，ISBN 978-7-04-065175-1。
- **2025 版重点修订全覆盖**：党的二十大与二十届三中全会《决定》、新质生产力（高技术/高效能/高质量）、战略性思维与顶层设计、“极宏观/极微观/极端条件/极综合交叉”、科学例外论四批判与“政策选择的诚实代理人”、e-科学/DeepSeek 学术交流、教育科技人才一体推进、生成式人工智能“向上向善”与中国马克思主义科技观“反思性”特征。
- **离线数据规模（v1.1.0 · 11 张 SQLite 表 / 10 份 JSON）**：
  - 7 章、21 节、**54/54 个二级目 100% 独立覆盖**、8 条跨章逻辑路径；
  - **85 条精讲知识卡**、**85 条核心术语与中西方学者辨析**、**50 条高频易混纠错**；
  - **51 条精确页码原书引文**、**10 张高频横向对比矩阵**；
  - **60 道结构化题库**（22 道原书思考题 + 12 道研究生课堂讨论专题 + 3 套零重合 100 分模拟卷）；
  - **18 组四步答疑实录**、**48 道中英文课堂研讨与口试问答**（33 中文 + 15 英文）、**6 张高清学术知识图解**。
- **版权与隐私声明**：仓库仅包含原创结构化知识提炼、页码索引、自编模拟题、自制矢量图解与离线脚本，不包含教材扫描件、PDF 原件或任何个人隐私路径。

## 仓库结构

- [SKILL.md](SKILL.md)　Skill 触发入口、CLI 命令索引与 2025 版概念红线
- [安装与使用.md](安装与使用.md)　安装步骤、对话触发示例与离线命令速查
- [agents/openai.yaml](agents/openai.yaml)　界面展示元数据与默认提示词
- [database/manifest.json](database/manifest.json)　v1.1.0 统计清单与全量 SHA-256 校验值
- [assets/](assets/fig06-system-overview.png)　6 张 2× 超采样高清学术知识图解（`fig01`–`fig06.png`）
- [scripts/knowledge.py](scripts/knowledge.py)　统一检索、引文、对比、六模式抽背、答疑、评分与组卷检查 CLI
- [scripts/build_db.py](scripts/build_db.py)　由 10 份 JSON 重建 11 表 `knowledge.sqlite3` 与校验清单
- [scripts/exam_docx.py](scripts/exam_docx.py)　零第三方依赖真题风 Word (`.docx`) 排版引擎
- [scripts/export_exam.py](scripts/export_exam.py)　三套内置模拟卷与自定义 JSON 一键导出学生卷/答案卷
- [scripts/export_handbook.py](scripts/export_handbook.py)　A4 纯黑打印风《期末/开卷速查复习手册.docx》一键导出
- [scripts/check_exam_pair.py](scripts/check_exam_pair.py)　学生卷与参考答案 `.docx` 同源联校脚本
- [scripts/generate_diagrams.py](scripts/generate_diagrams.py)　6 张学术知识图解可复现生成脚本
- [scripts/verify_package.py](scripts/verify_package.py)　哈希、54/54 目录覆盖、34 项 CLI、12 组回归测试、Word 导出与隐私链接全自动验证
- [references/knowledge.md](references/knowledge.md)　全书知识总目录（直达 7 份分章精讲、8 条跨章路径与 6 张图解）
- [references/quotes-and-comparisons.md](references/quotes-and-comparisons.md)　51 条原书精准引文与 10 大高频对比表
- [references/style-guide.md](references/style-guide.md) · [references/database.md](references/database.md) · [references/answering.md](references/answering.md) · [references/exam-design.md](references/exam-design.md)
- [references/corrections.md](references/corrections.md) · [references/tutoring-cases.md](references/tutoring-cases.md) · [references/practice.md](references/practice.md) · [references/interview-guide.md](references/interview-guide.md)
- [references/mock-paper-a.md](references/mock-paper-a.md) · [references/mock-paper-b.md](references/mock-paper-b.md) · [references/mock-paper-c.md](references/mock-paper-c.md)
- [references/maintenance.md](references/maintenance.md) · [references/changelog.md](references/changelog.md)
- [tests/representative_cases.json](tests/representative_cases.json) · [tests/validation_summary.json](tests/validation_summary.json)

## 验证

运行全自动验证脚本校验 11 份数据库文件哈希、54/54 二级目覆盖、34 项 CLI 子命令、12 组端到端回归测试、3 套 Word 模拟卷联校、2 套速查手册导出、8 张视觉资产及隐私/链接扫描：

```bash
python scripts/verify_package.py
```

最新验证结果记录在 [tests/validation_summary.json](tests/validation_summary.json)。
