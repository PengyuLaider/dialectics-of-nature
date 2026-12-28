<picture>
  <source media="(max-width: 600px)" srcset="docs/assets/cover-compact.jpg">
  <img src="docs/assets/cover.jpg" alt="自然辩证法 · 2025年版课程答疑、辨析、命题与解析" width="100%">
</picture>

# 自然辩证法概论（2025年版）Skill

面向高校硕士研究生和思政/工科教师的《自然辩证法概论（2025年版）》离线学习、答疑、命题与 Word 组卷 Skill（适配 Codex / Antigravity）。基于马克思主义理论研究和建设工程重点教材《自然辩证法概论（2025年版）》（第 4 版，高等教育出版社，2025 年 7 月，ISBN 978-7-04-065175-1），以全离线 SQLite + JSON 双轨知识库提供精准页码锚定、分级抽背、四步错解答疑、课堂研讨演练与真题风 Word 试卷一键导出。

[快速开始](#快速开始) · [使用示例](#使用示例) · [工作原理](#工作原理) · [资料与依据](#资料与依据) · [仓库结构](#仓库结构) · [验证](#验证)

## 快速开始

本 Skill 零第三方依赖，仅需 Python 3.7+ 标准库与内置 `sqlite3`，支持离线运行。

将本仓库克隆或复制到本地 Codex / Antigravity 的 `skills/dialectics-of-nature` 目录后即可直接触发或显式调用 `$dialectics-of-nature`：

```bash
# 查看全书章节大纲与统计
python scripts/knowledge.py outline
python scripts/knowledge.py stats

# 关键词检索 2025 版精讲知识卡（附精确印刷页码）
python scripts/knowledge.py search "科学例外论"

# 按章分级遮答抽背（学生作答后去掉 --student 核对讲评）
python scripts/knowledge.py drill --chapter 5 --level 必背 --student --limit 5

# 一键导出 A4 纯黑打印风 Word 学生卷与参考答案并自动联校
python scripts/export_exam.py --paper 闭卷期末A --out-dir ./output
python scripts/export_exam.py --paper 开卷论析B --out-dir ./output
python scripts/export_exam.py --paper 专题冲刺C --out-dir ./output
```

## 使用示例

### 1. 分节抽背与变条件追问

**提问**：抽查第一章第二节“系统、人工、生态自然观”的必背要点，先别给答案。

```bash
python scripts/knowledge.py review --chapter 1 --section 1.2 --student
# 学生作答后核对参考要点并追问变情境应用：
python scripts/knowledge.py get K01-010
python scripts/knowledge.py review --id K01-010 --follow-only
```

### 2. 学生错解四步答疑与分项核分

**提问**：学生把“观察渗透理论”写成“实验全是科学家主观编造，没有客观性”，请按 2025 版口径讲评并给出示范答卷。

```bash
python scripts/knowledge.py teaching "观察渗透理论" --view 答疑
python scripts/knowledge.py get Q015 --grade 8 9
```

输出严格遵循“肯定合理要点 → 定位首个概念偏差 → 还原 2025 版教材逻辑示范改写 → 换情境追问”四步法。

### 3. 开卷材料题组卷与 Word 双卷导出

**提问**：生成一套含新能源汽车全生命周期“双碳”和生成式 AI 风险决策的 100 分开卷论析卷，导出可打印 Word 学生卷和教师评分稿。

```bash
python scripts/export_exam.py --paper 开卷论析B --out-dir ./output
python scripts/check_exam_pair.py ./output/开卷论析B_学生卷.docx ./output/开卷论析B_参考答案.docx
```

## 工作原理

- **双轨离线知识库**：`database/` 同时维护可读 JSON 备份（8 份结构化数据）与 `knowledge.sqlite3`（9 张索引表），由 `scripts/build_db.py` 确定性重建并计算 `manifest.json` SHA-256 哈希。
- **按需渐进加载**：`SKILL.md` 保持简洁路由，长篇精讲按章拆分为 `references/chapters/ch-00-intro.md` ~ `ch-06-epilogue.md`，专题手册与三套零重合模拟卷按需调用。
- **2025 版口径锁死**：完整纳入第 4 版修订要点——党的二十大与二十届三中全会《决定》、新质生产力、战略性思维与顶层设计、科学例外论四批判与“政策选择的诚实代理人”、e-科学/DeepSeek 网络学术交流、教育科技人才一体推进、生成式人工智能“向上向善”以及中国马克思主义科技观“反思性”特征。
- **零依赖 Word 排版与联校**：`scripts/exam_docx.py` 直接生成标准 OOXML `.docx`（A4 纯黑打印风、Heading2/3/4 大纲级别、学术三线表与页脚页码），并由 `scripts/check_exam_pair.py` 自动核验学生卷与答案卷的题号、分值、小问及文本洁净度。

## 资料与依据

- **教材基准**：本书编写组：《自然辩证法概论（2025年版）》（马克思主义理论研究和建设工程重点教材，第 4 版），高等教育出版社，2025 年 7 月，ISBN 978-7-04-065175-1。
- **内置原创数据规模**：
  - 7 章（绪论 + 5 章 + 结束语）、21 节、54 个二级目、8 条跨章逻辑路径；
  - 75 条 2025 版精讲知识卡（精确标注印刷页码、经典原句、作答条件、易错点、抽背题与追问）；
  - 85 条核心概念与中西方学者/学派辨析、50 条高频易混纠错；
  - 52 道结构化题库（涵盖全书全部 22 道章末原书思考题、3 套零重合 100 分模拟卷与 4 道工科课堂研讨专题）；
  - 16 组全章学生错解四步答疑实录、42 道中英文课堂研讨与口试答辩问答（30 中文 + 12 英文）。
- **版权与隐私声明**：仓库仅包含原创结构化知识提炼、页码索引、自编模拟题与离线脚本，不包含教材原文扫描件、PDF 副本或任何个人隐私路径。

## 仓库结构

- [SKILL.md](SKILL.md)　Skill 触发入口、CLI 命令索引与 2025 版概念红线
- [agents/openai.yaml](agents/openai.yaml)　Skill 界面展示元数据与默认提示词
- [database/manifest.json](database/manifest.json)　知识库统计清单与全量 SHA-256 校验值
- [scripts/knowledge.py](scripts/knowledge.py)　统一检索、抽背、答疑、评分、蓝图与组卷检查 CLI
- [scripts/build_db.py](scripts/build_db.py)　由 JSON 重建 `knowledge.sqlite3` 与校验清单
- [scripts/exam_docx.py](scripts/exam_docx.py)　零第三方依赖真题风 Word (`.docx`) 排版引擎
- [scripts/export_exam.py](scripts/export_exam.py)　内置三套卷与自定义 JSON 一键导出学生卷/答案卷
- [scripts/check_exam_pair.py](scripts/check_exam_pair.py)　学生卷与参考答案 `.docx` 同源联校脚本
- [scripts/verify_package.py](scripts/verify_package.py)　全库哈希、外键、25 项 CLI、Word 导出与隐私链接全自动验证
- [references/knowledge.md](references/knowledge.md)　全书知识总目录（直达 7 份分章精讲与 8 条跨章路径）
- [references/style-guide.md](references/style-guide.md)　学科口径、去 AI 化书面语、零泄密命题与四步答疑宪章
- [references/database.md](references/database.md)　9 张 SQLite 表结构与全部 CLI 用法详解
- [references/answering.md](references/answering.md)　五类题型作答模板与分项评分规范
- [references/exam-design.md](references/exam-design.md)　12 种标准考法模板与三档难度校准蓝图
- [references/corrections.md](references/corrections.md)　50 条高频易混点与概念纠错手册
- [references/tutoring-cases.md](references/tutoring-cases.md)　16 组全章学生错解四步答疑实录
- [references/interview-guide.md](references/interview-guide.md)　42 道中英文课堂研讨与口试答辩手册
- [references/practice.md](references/practice.md)　全书 22 道原书思考题精解与工科讨论专题
- [references/mock-paper-a.md](references/mock-paper-a.md)　100 分硕士期末闭卷模拟卷（A 卷）
- [references/mock-paper-b.md](references/mock-paper-b.md)　100 分硕士期末开卷论析模拟卷（B 卷）
- [references/mock-paper-c.md](references/mock-paper-c.md)　100 分 2025 新版重点专题冲刺模拟卷（C 卷）

## 验证

运行全自动验证脚本校验哈希一致性、JSON/SQLite 同步、25 项 CLI 子命令、三套模拟卷 `paper-check` 与 `.docx` 导出联校以及隐私/链接扫描：

```bash
python scripts/verify_package.py
```

最新验证结果记录在 [tests/validation_summary.json](tests/validation_summary.json)。
