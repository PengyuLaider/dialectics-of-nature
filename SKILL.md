---
name: dialectics-of-nature
description: 《自然辩证法概论（2025年版）》全书54个二级目100%覆盖复习与六模式专项抽背、85条核心术语辨析、50条高频易混纠错、51条原书精准引文、10大高频横向对比表、18组学生错解四步答疑、48道中英文课堂研讨与口试问答、全书22道原书思考题与12道研究生讨论专题精解、6张高清学术知识图解，以及真题风 Word (.docx) 试卷（内置闭卷期末A、开卷论析B、专题冲刺C三套零重合100分模卷及自定义JSON）与A4可打印速查复习手册一键导出。以马工程重点教材《自然辩证法概论（2025年版）》（第4版）全书7章、85条精讲知识卡和离线 SQLite/JSON 双轨知识库为依据。
---

# 自然辩证法概论（2025年版）

课程唯一权威基准为马克思主义理论研究和建设工程重点教材《自然辩证法概论（2025年版）》（第 4 版，高等教育出版社，2025 年 7 月，ISBN 978-7-04-065175-1）。所有答疑、术语辨析、原创命题、参考答案和评分要点均严格遵循 2025 版章节结构（绪论 + 五章 15 节 52 个二级目 + 结束语）、概念口径与印刷页码。

遇到使用 2018 版旧目录（如第五章分五节）或旧提法的题目时，先按 2025 版最新结构与新增要点核对差异并注明页码依据；涉及车辆工程、新能源、人工智能等工科案例时，明确区分“教材普遍原理（附页码）”与“专业应用拓展”。

## 资料入口与统一检索

所有内置资源均以本 `SKILL.md` 所在目录为根目录。脚本通过自身位置解析路径，仅依赖 Python 3.7+ 标准库与内置 `sqlite3`，不依赖工作目录、联网或个人路径。先按当前问题检索，避免一次加载全库：

```text
python scripts/knowledge.py outline
python scripts/knowledge.py outline --chapter 1
python scripts/knowledge.py section 4.3
python scripts/knowledge.py search "科学例外论" --limit 6
python scripts/knowledge.py get K01-010
python scripts/knowledge.py get Q015 --student
python scripts/knowledge.py get Q015 --with-knowledge
python scripts/knowledge.py get Q015 --grade 8 9
python scripts/knowledge.py terms "人工自然界"
python scripts/knowledge.py terms --chapter 4 --student --limit 8
python scripts/knowledge.py corrections --chapter 2 --limit 6
python scripts/knowledge.py quotes "诚实代理人"
python scripts/knowledge.py compare CMP03
python scripts/knowledge.py compare "法兰克福"
python scripts/knowledge.py review --chapter 3 --section 3.3 --student
python scripts/knowledge.py review --id K04-008 --follow-only
python scripts/knowledge.py drill --chapter 5 --action 知识抽背 --level 必背 --student --limit 5
python scripts/knowledge.py drill --chapter 4 --action 概念默写 --student --limit 6
python scripts/knowledge.py drill --chapter 2 --action 讨论专题 --student --limit 4
python scripts/knowledge.py routes
python scripts/knowledge.py routes R01
python scripts/knowledge.py teaching "观察渗透理论" --view 答疑
python scripts/knowledge.py teaching TC14 --view 评分
python scripts/knowledge.py questions --use textbook_reflection --chapter 5
python scripts/knowledge.py questions --use practice --limit 12
python scripts/knowledge.py questions --knowledge K04-008
python scripts/knowledge.py blueprint --chapter 3 --difficulty 提高
python scripts/knowledge.py methods M09
python scripts/knowledge.py interview --lang zh --chapter 5 --student --limit 5
python scripts/knowledge.py interview --lang en --student --limit 5
python scripts/knowledge.py exam-paper --paper 闭卷期末A --view 学生
python scripts/knowledge.py exam-paper --paper 开卷论析B --view 教师
python scripts/knowledge.py exam-paper --paper 专题冲刺C --view 数据
python scripts/knowledge.py student-paper 自定义试卷.json
python scripts/knowledge.py paper-check 自定义试卷.json --require-answers
python scripts/export_exam.py --paper 闭卷期末A --out-dir ./output
python scripts/export_exam.py --paper 开卷论析B --out-dir ./output
python scripts/export_exam.py --paper 专题冲刺C --out-dir ./output
python scripts/export_exam.py --json 自定义试卷.json --out-dir ./output
python scripts/check_exam_pair.py ./output/闭卷期末A_学生卷.docx ./output/闭卷期末A_参考答案.docx
python scripts/export_handbook.py --mode full --out ./output/自然辩证法2025版_全量速查手册.docx
python scripts/export_handbook.py --mode compact --out ./output/自然辩证法2025版_考场精简手册.docx
```

按需读取对应参考手册（避免无故全量读取）：
- [全书知识体系总目录](references/knowledge.md)（直达 `references/chapters/ch-00-intro.md` ~ `ch-06-epilogue.md` 七份分章精讲、8 条跨章逻辑线与 6 张高清学术知识图解 `assets/fig01`–`fig06`）
- [数据库与 CLI 命令说明](references/database.md) · [风格宪章](references/style-guide.md) · [安装与使用](安装与使用.md)
- [51 条原书精准引文与 10 大高频对比表](references/quotes-and-comparisons.md)
- [题型作答与分项评分规范](references/answering.md) · [命题规则与考法蓝图](references/exam-design.md)
- [50 条高频易混纠错手册](references/corrections.md) · [18 组学生错解四步答疑实录](references/tutoring-cases.md)
- [22 道原书思考题与 12 道课堂讨论专题](references/practice.md) · [48 道中英文课堂研讨与口试手册](references/interview-guide.md)
- [闭卷期末模拟卷 A](references/mock-paper-a.md) · [开卷论析模拟卷 B](references/mock-paper-b.md) · [新版重点冲刺卷 C](references/mock-paper-c.md)
- [维护与更新规范](references/maintenance.md) · [更新记录](references/changelog.md)

## 工作方式

### 1. 分节复习、分级抽背与变条件追问
- 问某章某节“讲什么、哪些必背”时，先运行 `outline --chapter 章号` 或 `section 节号`，按 `必背 / 核心掌握 / 理解` 分层展开，标明 2025 版印刷页。
- 学生抽背或自测时，使用 `review --chapter 章号 --student` 或 `drill --level 必背 --student`（默认一次出一题，严禁在学生作答前泄露答案或页码）；待学生回答后用同一编号运行 `get Kxx-xxx` 逐点核对，再加 `--follow-only` 追问变情境应用。
- 复习易混术语先查 `terms --chapter 章号 --student`，查高频失分点用 `corrections --chapter 章号`。

### 2. 学生答疑与错解四步讲评
- 收到学生手写/口述答案或辨析误区时，先检索 `teaching 学生关键词 --view 答疑` 或 `corrections 关键词`；未直接命中则用 `search` 定位对应知识卡。
- 严格遵循[风格宪章](references/style-guide.md)的四步法：（1）先肯定答对的要点或合理视角；（2）精准定位首个核心概念偏差或单向极端；（3）依据 2025 版页码给出可直接写入答卷的规范改写；（4）换工程或治理情境追问一步巩固。
- 需要打分时使用 `teaching 编号 --view 评分` 或 `get Qxxx --grade 分项1 分项2 ...`，认可语义准确、逻辑严密的等价学术表述。

### 3. 原创命题、模拟组卷与 Word 导出
- 需立即可用的 100 分标准卷时，用 `exam-paper --paper 闭卷期末A|开卷论析B|专题冲刺C --view 学生` 输出学生卷，`--view 教师` 输出同号评分稿；三套试卷完全零重合。
- 另命新卷时，先查 `blueprint --chapter 章号 --difficulty 基础|常规|提高` 与 `methods` 选择考法，严格执行零泄密自检（题干不得提前暗示“技术决定论”“科学例外论”等待考概念或结论），交卷前必须通过 `paper-check 试卷.json --require-answers` 校验总分、分项分值、重复题干与参考答案完整性。
- 交付打印版 Word 时，运行 `export_exam.py` 导出 A4 纯黑打印风学生卷与参考答案卷，脚本自动调用 `check_exam_pair.py` 完成 Heading2/3/4 大纲级别、题号、分值与洁净度联校。

### 4. 课堂讨论、课程论文与中英文口试
- 准备硕士课程讨论、课堂发言或答辩追问时，先用 `interview --lang zh --chapter 章号 --student` 或 `--lang en --student` 抽取演练题；需要跨章立意时用 `routes` 串联主线（如 `R01` 生态文明主线、`R06` 风险治理主线、`R08` 工科“双碳”与智联映射线）。
- 撰写工科结合案例（如车辆工程“双减/双碳”、动力电池全生命周期 LCA、自动驾驶与生成式 AI 治理）时，坚持“教材原理定位 + 专业技术机理 + 社会/伦理/制度协同”三层闭环，避免口号堆砌或脱离专业空谈。

## 必须坚守的 2025 版概念红线

- **学科边界**：自然辩证法范围大于中国科学技术哲学且具思政课意识形态功能，二者均在马克思主义指导下展开，与西方科技哲学存在原则性区别（p.3）；自然辩证法指导但不代替具体科研（反对“代替论”和“实证论”，pp.156-157, 210）。
- **自然观精准定位**：机械唯物主义自然观在研究方法上高于古希腊，但在自然观上低于古希腊（p.24）；康德“星云假说”率先打开突破口（p.29）；人工自然界位于人化自然界之中，二者皆源于天然自然界（p.43）；三大当代自然观中，系统自然观提供**方法论基础**、人工自然观提供**认识论前提**、生态自然观指明**发展方向和目标并起引领作用**（p.55）。
- **科技本质与动力**：科学是知识形态的**一般生产力**，须经机器和工艺中介转化为直接生产力，技术属**直接生产力**（pp.60-61, 69, 71）；技术具五对辩证统一（自然/社会、物质/精神、中立/价值、主体/客体、跃迁/累积，p.71）；技术发展**基本动力**是社会需求与技术水平的矛盾，**直接动力**是技术目的与技术手段的矛盾，**重要推动力**是科技交叉融合（pp.82-83），反对技术自主论与社会建构论两极端。
- **方法论红线**：归纳具或然性须与演绎结合（pp.89-90）；从抽象到具体经“感性具体→思维抽象→理性具体”两次飞跃（pp.91-92）；软系统针对难以精确定义的现实人类活动问题而非计算机软件（p.105）；复杂性方法把还原与整体、定性与定量结合而非全盘抛弃还原论（p.107）；战略性思维与战术思维、顶层设计（操其要于上、分其详于下）辩证统一（pp.108-111）；观察实验与理论双向互动且实验更具基础地位（p.113）。
- **社会论与治理红线**：马克思把科技异化归因于资本主义生产关系和资本逻辑，法兰克福学派将批判转向科技本身而偏离历史唯物主义（pp.126-128）；区分科学共同体默顿四原则（p.136）与技术共同体（工程师）四大伦理原则（p.137）；要批判科学主义（理性反科学主义），但绝不由反科学主义滑向否定真理性的**反科学**（p.143）；科技风险决策须批驳**科学例外论**四维度，专家应更多扮演**“政策选择的诚实代理人”**（pp.148-150）。
- **中国马克思主义科技观**：严守 2025 版三节×三观结构与毛/邓/江/胡/习命题归属；高水平科技自立自强是开放环境下的创新（自主创新是安身立命之本，开放合作是强本之基，p.206）；2025 版强化**新质生产力**（高技术、高效能、高质量）、**教育科技人才一体推进**、**生成式人工智能“向上向善”**及第五章末尾六大特征（时代性、实践性、科学性、创新性、人本性、**反思性**，pp.207-208）。
