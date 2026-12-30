# 数据库与 CLI 命令说明（v1.1.0）

本数据库以《自然辩证法概论（2025年版）》为唯一基准，采用 **SQLite（`database/knowledge.sqlite3`）+ 10 份 JSON 备份 + `manifest.json` SHA-256 校验清单**双轨离线封装，零第三方依赖（仅用 Python 3.7+ 标准库），不依赖联网、API 密钥或个人绝对路径。

## 一、数据库结构（11 张 SQLite 表）

| 表名 | 对应 JSON | 记录规模 | 核心字段 |
|---|---|---|---|
| `metadata` | `manifest.json` / `blueprints.json` | 元数据 | `textbook`、`credits_hours`、`blueprints` |
| `chapters` | `curriculum.json` | 7 章（绪论+5章+结束语） | `chapter`、`code`、`name`、`pages`、`summary`、`sections_json`、`reflection_questions_json` |
| `routes` | `curriculum.json` | 8 条跨章逻辑线 | `id`、`name`、`reason`、`chapters_json`、`ids_json` |
| `knowledge` | `knowledge.json` | 85 条（54/54二级目100%覆盖） | `id`、`chapter`、`section`、`subsection`、`level`、`book_pages`、`statement`、`key_points`、`quotes`、`conditions`、`pitfalls`、`review_prompt`、`follow_up` |
| `terms` | `terms.json` | 85 条核心概念/学者辨析 | `id`、`term`、`en_or_alias`、`chapter`、`book_pages`、`definition`、`distinction` |
| `corrections` | `corrections.json` | 50 条高频易混纠错 | `id`、`chapter`、`section`、`title`、`misconception`、`correction`、`textbook_rule` |
| `quotes` | `quotes.json` | 51 条原书精准引文 | `id`、`chapter`、`book_pages`、`speaker`、`quote`、`source`、`exam_usage` |
| `comparisons` | `comparisons.json` | 10 张高频横向对比表 | `id`、`chapter`、`title`、`book_pages`、`columns`、`rows`、`takeaway` |
| `questions` | `question_bank.json` | 60 题（3套卷+22思考题+12讨论） | `id`、`chapter`、`kind`、`difficulty`、`use`、`points`、`prompt`、`answer_steps`、`marking`、`knowledge`、`book_pages` |
| `teaching_cases` | `teaching_cases.json` | 18 组四步错解答疑 | `id`、`chapter`、`topic`、`prompt`、`student`、`first_error`、`reply`、`answer`、`rubric`、`equivalent`、`variation` |
| `interview_qa` | `interview_qa.json` | 48 道中英文讨论/口试问答 | `id`、`lang`（zh/en）、`chapter`、`topic`、`question`、`oral_answer`、`key_points`、`follow_ups` |

## 二、统一检索与教学 CLI（`scripts/knowledge.py`）

所有命令均须从 Skill 根目录或以脚本绝对路径调用：

```text
# 1. 目录与分章分节浏览
python scripts/knowledge.py outline
python scripts/knowledge.py outline --chapter 1
python scripts/knowledge.py outline --chapter 3 --section 3.3
python scripts/knowledge.py section 4.3
python scripts/knowledge.py routes
python scripts/knowledge.py routes R01

# 2. 关键词检索与单条精查（支持 K/T/E/Q/R/TC/IQ 任意编号）
python scripts/knowledge.py search "科学例外论"
python scripts/knowledge.py search "战略性思维" --chapter 3 --limit 6
python scripts/knowledge.py get K01-010
python scripts/knowledge.py get Q015 --student
python scripts/knowledge.py get Q015 --with-knowledge
python scripts/knowledge.py get Q015 --grade 8 9

# 3. 术语辨析、高频纠错、原书精准引文与横向对比表
python scripts/knowledge.py terms "人工自然界"
python scripts/knowledge.py terms --chapter 4 --student --limit 8
python scripts/knowledge.py corrections --chapter 2 --limit 6
python scripts/knowledge.py corrections "反科学主义"
python scripts/knowledge.py quotes "诚实代理人"
python scripts/knowledge.py compare CMP03
python scripts/knowledge.py compare "法兰克福"

# 4. 分节抽背、六模式专项训练与变条件追问（加 --student 遮答）
python scripts/knowledge.py review --chapter 1 --section 1.2 --student
python scripts/knowledge.py review --id K04-008 --student
python scripts/knowledge.py review --id K04-008 --follow-only
python scripts/knowledge.py drill --chapter 5 --action 知识抽背 --level 必背 --student --limit 5
python scripts/knowledge.py drill --chapter 4 --action 概念默写 --student --limit 5
python scripts/knowledge.py drill --chapter 2 --action 讨论专题 --student --limit 5

# 5. 四步答疑与模拟评分
python scripts/knowledge.py teaching "观察渗透理论" --view 答疑
python scripts/knowledge.py teaching TC14 --view 评分
python scripts/knowledge.py teaching --chapter 4 --view 命题

# 6. 题库、命题蓝图与考法模板
python scripts/knowledge.py questions --chapter 4 --limit 5
python scripts/knowledge.py questions --use textbook_reflection --chapter 5
python scripts/knowledge.py questions --knowledge K04-008
python scripts/knowledge.py blueprint --chapter 3 --difficulty 提高
python scripts/knowledge.py methods M09

# 7. 课堂研讨与中英文口试问答
python scripts/knowledge.py interview --lang zh --chapter 5 --student --limit 5
python scripts/knowledge.py interview --lang en --student --limit 5

# 8. 内置三套模拟卷、自拟卷排版与联校
python scripts/knowledge.py exam-paper --paper 闭卷期末A --view 学生
python scripts/knowledge.py exam-paper --paper 开卷论析B --view 教师
python scripts/knowledge.py exam-paper --paper 专题冲刺C --view 数据
python scripts/knowledge.py student-paper 自定义试卷.json
python scripts/knowledge.py paper-check 自定义试卷.json --require-answers
python scripts/knowledge.py stats
```

## 三、Word 试卷与速查手册一键导出及题答联校

```text
python scripts/export_exam.py --paper 闭卷期末A --out-dir ./output
python scripts/export_exam.py --paper 开卷论析B --out-dir ./output
python scripts/export_exam.py --paper 专题冲刺C --out-dir ./output
python scripts/export_exam.py --json 自定义试卷.json --out-dir ./output
python scripts/check_exam_pair.py ./output/闭卷期末A_学生卷.docx ./output/闭卷期末A_参考答案.docx
python scripts/export_handbook.py --mode full --out ./output/自然辩证法2025版_全量速查手册.docx
python scripts/export_handbook.py --mode compact --out ./output/自然辩证法2025版_考场精简手册.docx
```

## 四、自拟卷 JSON 格式与 `paper-check` 校验规则

单题或整卷 JSON 结构如下：

```json
{
  "title": "《自然辩证法概论（2025年版）》阶段测验",
  "mode": "闭卷",
  "minutes": 90,
  "total_points": 18,
  "sections": [
    {
      "name": "一、辨析与简答",
      "questions": [
        {
          "chapter": 4,
          "points": 8,
          "marking": [2, 3, 3],
          "prompt": "判断正误并说明理由：“批判科学主义就必然要求否定科学的客观真理性。”",
          "answer_steps": [
            "（1）判断：错误（2分）。",
            "（2）批判科学主义属理性反科学主义（3分）。",
            "（3）绝不能由反科学主义走向否定科学真理性的反科学（3分）。"
          ]
        },
        {
          "chapter": 3,
          "points": 10,
          "marking": [4, 3, 3],
          "prompt": "简述战略性思维的内涵，并说明战略、战术与顶层设计的统一关系。",
          "answer_steps": [
            "（1）内涵与四决定因素（4分）。",
            "（2）战略坚定性与策略灵活性统一（3分）。",
            "（3）顶层设计须“操其要于上”与“分其详于下”协同（3分）。"
          ]
        }
      ]
    }
  ]
}
```

`paper-check` 自动核查：总分与各题合计、每题 `sum(marking) == points`、重复题干、`--require-answers` 下的漏答/占位符（“略”“待补”“TODO”）及小问编号一致性。
