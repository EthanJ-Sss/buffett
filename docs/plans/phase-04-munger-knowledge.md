# Phase 4: 知识库内容填充 — 芒格（深度版）

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 全面、深度填充芒格相关知识库。芒格是整个模拟器中"多学科思维"的灵魂。他的思维模型体系、认知偏误分析、逆向思维方法论是区别于一般投资教育工具的核心差异化。务必做到：思维模型覆盖尽可能广，每个模型有投资应用，每个哲学有原文出处。

**预估时间:** 3-4天（内容密集型任务）

**依赖:** Phase 2（知识库结构）

**可并行:** 与 Phase 3（巴菲特内容）同时进行

---

## 知识来源清单（必须全部覆盖）

### 一级来源（芒格本人的一手材料）

| 来源 | 时间跨度 | 知识库用途 |
|------|---------|-----------|
| **Wesco Financial 致股东信** | 1983-2011 | 芒格独立的投资思考 |
| **Daily Journal 年度股东会 Q&A** | 2014-2023, 10年 | 晚年最新思想、对科技和中国的看法 |
| **Wesco Financial 年度股东会 Q&A** | 1986-2011 | 芒格独立主持，无巴菲特的场合 |
| **伯克希尔年度股东大会（芒格部分）** | 1994-2023 | 与巴菲特的互动、补充和纠正 |
| **人类误判心理学演讲** | 1995 (哈佛), 2005 (修订版) | 25种认知偏误——芒格最重要的学术贡献 |
| **USC 商学院演讲 "论普世智慧"** | 1994 | 多学科思维的完整宣言 |
| **哈佛大学毕业典礼演讲** | 1986 "如何让自己的生活悲惨" | 逆向思维的经典示范 |
| **斯坦福法学院演讲** | 多次 | 法律与商业的交叉思考 |
| **慈善圆桌会议演讲** | 2000s | 芒格论教育体系和社会问题 |
| **CNBC / Bloomberg 访谈** | 多次 | 实时市场观点 |
| **BBC 纪录片** | 2018 | 芒格的生活哲学 |

### 二级来源（关于芒格的权威著作）

| 书籍 | 作者/编者 | 侧重点 | 知识库用途 |
|------|----------|--------|-----------|
| 《穷查理宝典》(Poor Charlie's Almanack) | Peter Kaufman 编 | 最全面的芒格思想集 | **核心来源**：演讲全文、思维模型、人生智慧 |
| 《查理·芒格的原则》(Tao of Charlie Munger) | David Clark | 芒格语录精选+解读 | 语录来源 |
| 《探索智慧：从达尔文到芒格》(Seeking Wisdom) | Peter Bevelin | 将芒格思想与各学科融合 | 思维模型的深度扩展 |
| 《芒格之道》(Charlie Munger: The Complete Investor) | Tren Griffin | 系统化芒格投资哲学 | 投资方法论 |
| 《查理·芒格传》(Damn Right!) | Janet Lowe | 唯一传记 | 人生经历、性格特征 |
| 《投资的格栅理论》(Investing: The Last Liberal Art) | Robert Hagstrom | 受芒格启发的多学科投资 | 格栅理论（Latticework）方法论 |
| 《影响力》(Influence) | Robert Cialdini | 芒格极力推荐 | 社会心理学模型 |
| 《思考，快与慢》(Thinking, Fast and Slow) | Daniel Kahneman | 与芒格认知偏误互相印证 | 心理学模型补充 |
| 《枪炮、病菌与钢铁》(Guns, Germs, and Steel) | Jared Diamond | 芒格推荐，宏观思维 | 历史学/地理学模型 |
| 《自私的基因》(The Selfish Gene) | Richard Dawkins | 芒格推荐 | 进化论模型 |
| 《穷理查年鉴》(Poor Richard's Almanack) | Benjamin Franklin | 芒格效仿的榜样 | 人生智慧 |

### 三级来源（学术补充）

| 来源 | 用途 |
|------|------|
| 行为经济学核心论文（Kahneman, Tversky） | 认知偏误的学术基础 |
| 进化心理学研究 | 误判心理学的科学根基 |
| 复杂系统理论 | 合力效应的理论框架 |
| Santa Fe Institute 研究 | 芒格推崇的跨学科研究机构 |

---

## 交付物

- [x] 芒格投资哲学 **10 篇** 核心文档完成
- [x] 思维模型 **50+ 个**（覆盖 **10 大学科**）
- [x] 25 种认知偏误 **每种独立详细文档**
- [x] 经典演讲 **6 篇** 深度摘要完成
- [x] 投资案例 **8 篇** 完成
- [x] Wesco Financial 信件精华索引
- [x] Daily Journal 年度股东会精华（10年）
- [x] 语录索引（至少 **80 条**，按主题+来源双重索引）
- [x] 芒格推荐书单完整版
- [x] 芒格人生时间线完成

---

## Task 1: 芒格投资与人生哲学文档（10篇）

**原有 5 篇扩充为 10 篇，新增 5 个核心主题。**

**Files:**
- Create: `backend/knowledge/munger/philosophy/worldly-wisdom.md`
- Create: `backend/knowledge/munger/philosophy/inversion.md`
- Create: `backend/knowledge/munger/philosophy/checklist-method.md`
- Create: `backend/knowledge/munger/philosophy/lollapalooza-effect.md`
- Create: `backend/knowledge/munger/philosophy/multidisciplinary.md`
- Create: `backend/knowledge/munger/philosophy/circle-of-competence.md` ← **新增**
- Create: `backend/knowledge/munger/philosophy/sit-on-your-ass-investing.md` ← **新增**
- Create: `backend/knowledge/munger/philosophy/avoiding-stupidity.md` ← **新增**
- Create: `backend/knowledge/munger/philosophy/rational-thinking.md` ← **新增**
- Create: `backend/knowledge/munger/philosophy/moral-character.md` ← **新增**

**每篇文档结构要求（增强版）：**

```markdown
---
title: "[概念名称]"
category: "investment_philosophy"
author: "munger"
sources: ["精确来源：书名/演讲/年度股东会年份"]
related: ["关联概念id"]
tags: []
difficulty: "beginner|intermediate|advanced"
summary: "200字以内核心摘要"
---

# [概念名称]

## 核心概念
[500-800字，通俗解释]

## 概念起源与发展
[芒格何时提出/何时开始强调这个概念]

## 芒格的原话阐述
[至少 3-5 条直接引用，标注来源]

## 与巴菲特的互动
[巴菲特如何回应/采纳芒格的这个观点]

## 投资应用案例
[至少 2-3 个实际案例]

## 超越投资的应用
[在人生、事业、决策中的应用]

## 常见误解
[人们对这个概念的常见误读]

## 延伸阅读
[相关书籍、演讲、致股东信]

## 经典语录集
[5-8 条相关语录]
```

### 新增主题详细内容要点

**Step 6: `circle-of-competence.md` — 芒格版能力圈**

内容要点：
- 芒格的能力圈比巴菲特更宽（涵盖更多学科）
- "知道自己不知道什么比知道什么更重要"
- 芒格如何跨入新领域（BYD/科技投资）
- 与巴菲特的差异：芒格更愿意扩展边界
- 但核心不变："太难的事情我们就跳过"

**Step 7: `sit-on-your-ass-investing.md` — "坐着不动"投资法**

内容要点：
- "投资中最赚钱的行为是什么都不做"
- 交易成本和税收的复利破坏
- 芒格的极低换手率
- 与现代频繁交易文化的对比
- Daily Journal 的投资组合（极度集中、极少交易）
- "聪明人因为活动过度而受损"

**Step 8: `avoiding-stupidity.md` — 避免愚蠢比追求聪明更重要**

内容要点：
- 逆向思维的进化版本
- "我只想知道我会死在哪里，然后永远不去那里"
- 投资者的自我毁灭模式清单
- 人们如何因为嫉妒、贪婪、过度自信而亏钱
- 芒格的"不做清单"比"做清单"更重要
- 与认知偏误体系的关系

**Step 9: `rational-thinking.md` — 理性思维**

内容要点：
- 芒格将理性视为最高美德
- 理性 vs 智力——为什么高智商的人也会做蠢事
- 理性决策的障碍（情感、社会压力、自我欺骗）
- 如何训练理性思维
- 芒格的个人纪律
- 引用 Benjamin Franklin 的理性传统

**Step 10: `moral-character.md` — 品格与信任**

内容要点：
- "钓鱼的第一条规则是去有鱼的地方钓鱼"
- 选择合作伙伴的标准：信任 > 能力
- 声誉的复利效应
- 与巴菲特 60 年合作的信任基础
- "找一个你愿意比自己更富有的合伙人"
- 在商业中，品格最终决定命运

---

## Task 2: 思维模型体系（50+ 个，10大学科）

**从原有 20 个大幅扩充为 50+ 个，新增 4 个学科（历史学、会计学、统计学、哲学）。**

### 2.1 数学模型（6个）

**Files:**
- Create: `backend/knowledge/munger/mental-models/mathematics/compound-interest.md`
- Create: `backend/knowledge/munger/mental-models/mathematics/probability.md`
- Create: `backend/knowledge/munger/mental-models/mathematics/permutation.md`
- Create: `backend/knowledge/munger/mental-models/mathematics/algebra-inversion.md` ← **新增**
- Create: `backend/knowledge/munger/mental-models/mathematics/power-law.md` ← **新增**
- Create: `backend/knowledge/munger/mental-models/mathematics/decision-tree.md` ← **新增**

**新增要点：**
- `algebra-inversion.md` — 代数中的逆向推导，芒格逆向思维的数学基础
- `power-law.md` — 幂律分布，少数投资贡献绝大部分回报
- `decision-tree.md` — 决策树与期望值计算，Fermat/Pascal 的概率论

### 2.2 心理学模型（12个）

**Files:**
- Create: `backend/knowledge/munger/mental-models/psychology/25-cognitive-biases.md` — 总览文档
- Create: `backend/knowledge/munger/mental-models/psychology/incentive-effects.md`
- Create: `backend/knowledge/munger/mental-models/psychology/social-proof.md`
- Create: `backend/knowledge/munger/mental-models/psychology/commitment-consistency.md`
- Create: `backend/knowledge/munger/mental-models/psychology/availability-bias.md`
- Create: `backend/knowledge/munger/mental-models/psychology/authority-misinfluence.md` ← **新增**
- Create: `backend/knowledge/munger/mental-models/psychology/deprival-superreaction.md` ← **新增**
- Create: `backend/knowledge/munger/mental-models/psychology/envy-jealousy.md` ← **新增**
- Create: `backend/knowledge/munger/mental-models/psychology/contrast-misreaction.md` ← **新增**
- Create: `backend/knowledge/munger/mental-models/psychology/stress-influence.md` ← **新增**
- Create: `backend/knowledge/munger/mental-models/psychology/association.md` ← **新增**
- Create: `backend/knowledge/munger/mental-models/psychology/liking-loving.md` ← **新增**

**新增要点：**
- `authority-misinfluence.md` — 权威误导倾向，Milgram 实验
- `deprival-superreaction.md` — 被剥夺超级反应，损失厌恶的极端版本
- `envy-jealousy.md` — 嫉妒，"驱动世界的不是贪婪而是嫉妒"
- `contrast-misreaction.md` — 对比误反应，锚定效应的心理基础
- `stress-influence.md` — 压力影响，极端压力下的非理性决策
- `association.md` — 联想倾向，品牌效应的心理基础
- `liking-loving.md` — 喜好/热爱倾向，对"自己持有的股票"的偏爱

### 2.3 经济学模型（8个）

**Files:**
- Create: `backend/knowledge/munger/mental-models/economics/scale-advantages.md`
- Create: `backend/knowledge/munger/mental-models/economics/competitive-destruction.md`
- Create: `backend/knowledge/munger/mental-models/economics/opportunity-cost.md`
- Create: `backend/knowledge/munger/mental-models/economics/supply-demand.md`
- Create: `backend/knowledge/munger/mental-models/economics/incentive-structure.md` ← **新增**
- Create: `backend/knowledge/munger/mental-models/economics/comparative-advantage.md` ← **新增**
- Create: `backend/knowledge/munger/mental-models/economics/tragedy-of-commons.md` ← **新增**
- Create: `backend/knowledge/munger/mental-models/economics/network-effects.md` ← **新增**

**新增要点：**
- `incentive-structure.md` — 激励结构设计（超越心理学层面的经济学分析）
- `comparative-advantage.md` — 比较优势，专注于自己最擅长的事
- `tragedy-of-commons.md` — 公地悲剧，监管的必要性
- `network-effects.md` — 网络效应，科技公司护城河的核心

### 2.4 生物学模型（5个）

**Files:**
- Create: `backend/knowledge/munger/mental-models/biology/evolution.md`
- Create: `backend/knowledge/munger/mental-models/biology/red-queen-effect.md`
- Create: `backend/knowledge/munger/mental-models/biology/ecosystem.md`
- Create: `backend/knowledge/munger/mental-models/biology/adaptation.md` ← **新增**
- Create: `backend/knowledge/munger/mental-models/biology/niche-strategy.md` ← **新增**

**新增要点：**
- `adaptation.md` — 适应性，企业如何适应环境变化
- `niche-strategy.md` — 生态位策略，小企业如何在巨头间生存

### 2.5 物理学模型（5个）

**Files:**
- Create: `backend/knowledge/munger/mental-models/physics/critical-mass.md`
- Create: `backend/knowledge/munger/mental-models/physics/mean-reversion.md`
- Create: `backend/knowledge/munger/mental-models/physics/entropy.md`
- Create: `backend/knowledge/munger/mental-models/physics/feedback-loops.md` ← **新增**
- Create: `backend/knowledge/munger/mental-models/physics/equilibrium.md` ← **新增**

**新增要点：**
- `feedback-loops.md` — 正反馈和负反馈循环，泡沫和崩溃的物理学
- `equilibrium.md` — 均衡态，市场为什么趋向均衡但永远不完美

### 2.6 工程学模型（4个）

**Files:**
- Create: `backend/knowledge/munger/mental-models/engineering/redundancy.md`
- Create: `backend/knowledge/munger/mental-models/engineering/breakpoint.md`
- Create: `backend/knowledge/munger/mental-models/engineering/margin-of-safety-engineering.md` ← **新增**
- Create: `backend/knowledge/munger/mental-models/engineering/systems-thinking.md` ← **新增**

**新增要点：**
- `margin-of-safety-engineering.md` — 工程安全边际，桥梁设计的安全系数 → 投资的安全边际
- `systems-thinking.md` — 系统思维，理解整体而非局部

### 2.7 统计学模型（3个）← **新增学科**

**Files:**
- Create: `backend/knowledge/munger/mental-models/statistics/base-rate.md`
- Create: `backend/knowledge/munger/mental-models/statistics/regression-to-mean.md`
- Create: `backend/knowledge/munger/mental-models/statistics/survivorship-bias.md`

**要点：**
- `base-rate.md` — 基础概率（Base Rate），投资者最常忽视的统计概念
- `regression-to-mean.md` — 统计回归均值，高增长不可持续的数学原因
- `survivorship-bias.md` — 幸存者偏差，我们只看到成功的投资者

### 2.8 会计学模型（3个）← **新增学科**

**Files:**
- Create: `backend/knowledge/munger/mental-models/accounting/accounting-is-language.md`
- Create: `backend/knowledge/munger/mental-models/accounting/earnings-quality.md`
- Create: `backend/knowledge/munger/mental-models/accounting/goodwill-vs-reality.md`

**要点：**
- `accounting-is-language.md` — 会计是商业语言，但有局限性
- `earnings-quality.md` — 盈余质量，区分真实盈利和会计操纵
- `goodwill-vs-reality.md` — 商誉 vs 经济现实，巴菲特 1983 年信中的阐述

### 2.9 哲学模型（2个）← **新增学科**

**Files:**
- Create: `backend/knowledge/munger/mental-models/philosophy/first-principles.md`
- Create: `backend/knowledge/munger/mental-models/philosophy/occams-razor.md`

**要点：**
- `first-principles.md` — 第一性原理，从基础事实出发推理
- `occams-razor.md` — 奥卡姆剃刀，简单解释优于复杂解释

### 2.10 历史学模型（2个）← **新增学科**

**Files:**
- Create: `backend/knowledge/munger/mental-models/history/history-rhymes.md`
- Create: `backend/knowledge/munger/mental-models/history/great-man-vs-trend.md`

**要点：**
- `history-rhymes.md` — 历史不会重复但会押韵，金融泡沫的历史规律
- `great-man-vs-trend.md` — 伟人 vs 趋势，管理层能力 vs 行业命运

### 更新索引

**Step: 更新 `backend/knowledge/munger/mental-models/index.json`**

添加全部 50+ 个思维模型的索引条目，包括新增的 4 个学科。增加模型间的关联关系。

---

## Task 3: 25 种人类误判倾向（每种独立文档）

**这是芒格最重要的学术贡献，值得给予最高权重。**

**Files:**
- Modify: `backend/knowledge/munger/mental-models/psychology/25-cognitive-biases.md` — 总览
- Create: 25 个独立文档（每种偏误一个文件）

**完整的 25 种误判倾向清单：**

| # | 偏误名称 | 文件名 | 重要程度 |
|---|---------|--------|---------|
| 1 | 奖励和惩罚超级反应倾向 | `bias-01-reward-punishment.md` | ★★★★★ |
| 2 | 喜欢/热爱倾向 | `bias-02-liking-loving.md` | ★★★★ |
| 3 | 讨厌/憎恨倾向 | `bias-03-disliking-hating.md` | ★★★★ |
| 4 | 避免怀疑倾向 | `bias-04-doubt-avoidance.md` | ★★★ |
| 5 | 避免不一致性倾向 | `bias-05-inconsistency-avoidance.md` | ★★★★★ |
| 6 | 好奇心倾向 | `bias-06-curiosity.md` | ★★★ |
| 7 | 康德式公平倾向 | `bias-07-kantian-fairness.md` | ★★★ |
| 8 | 嫉妒/羡慕倾向 | `bias-08-envy-jealousy.md` | ★★★★★ |
| 9 | 回馈倾向 | `bias-09-reciprocation.md` | ★★★★ |
| 10 | 受简单联想影响的倾向 | `bias-10-simple-association.md` | ★★★★ |
| 11 | 简单的、避免痛苦的心理否认 | `bias-11-pain-avoiding-denial.md` | ★★★★ |
| 12 | 自视过高的倾向 | `bias-12-excessive-self-regard.md` | ★★★★★ |
| 13 | 过度乐观倾向 | `bias-13-over-optimism.md` | ★★★★ |
| 14 | 被剥夺超级反应倾向 | `bias-14-deprival-superreaction.md` | ★★★★★ |
| 15 | 社会认同倾向 | `bias-15-social-proof.md` | ★★★★★ |
| 16 | 对比误反应倾向 | `bias-16-contrast-misreaction.md` | ★★★★ |
| 17 | 压力影响倾向 | `bias-17-stress-influence.md` | ★★★ |
| 18 | 错误衡量易得性倾向 | `bias-18-availability-misweighing.md` | ★★★★ |
| 19 | 不用就忘倾向 | `bias-19-use-it-or-lose-it.md` | ★★★ |
| 20 | 化学物质错误影响倾向 | `bias-20-drug-misinfluence.md` | ★★ |
| 21 | 衰老的错误影响倾向 | `bias-21-senescence-misinfluence.md` | ★★ |
| 22 | 权威错误影响倾向 | `bias-22-authority-misinfluence.md` | ★★★★★ |
| 23 | 废话倾向 | `bias-23-twaddle.md` | ★★★ |
| 24 | 重视理由倾向 | `bias-24-reason-respecting.md` | ★★★ |
| 25 | 多种心理倾向共同作用产生极端后果 | `bias-25-lollapalooza.md` | ★★★★★ |

**每种偏误的文档结构：**

```markdown
---
title: "#N [偏误名称]"
category: "mental_model"
author: "munger"
discipline: "psychology"
bias_number: N
sources: ["Poor Charlie's Almanack, Chapter X", "Psychology of Human Misjudgment (1995/2005)"]
related: ["关联偏误"]
tags: ["cognitive-bias", "psychology"]
severity: "★ 数量"
summary: ""
---

# #N [偏误名称]

## 定义
[芒格的原文定义]

## 心理学基础
[这种偏误背后的心理学/神经科学原理]

## 芒格的阐述
[芒格原话，来自演讲或《穷查理宝典》]

## 经典实验/案例
[相关心理学实验：Milgram、Asch、Zimbardo 等]

## 在投资中的表现
[投资者如何受此偏误影响，具体例子]
- 场景1: ...
- 场景2: ...

## 在商业中的表现
[企业管理和商业决策中的体现]

## 防范策略
[芒格建议的对策]
1. ...
2. ...

## 与其他偏误的交互
[如何与其他偏误叠加产生合力效应]

## 相关语录
> "引用" — 来源
```

---

## Task 4: 芒格经典演讲（6篇深度摘要）

**从原有 3 篇扩充为 6 篇。**

**Files:**
- Create: `backend/knowledge/munger/speeches/psychology-of-misjudgment.md`
- Create: `backend/knowledge/munger/speeches/usc-worldly-wisdom.md`
- Create: `backend/knowledge/munger/speeches/harvard-how-to-be-miserable.md`
- Create: `backend/knowledge/munger/speeches/art-of-stock-picking.md` ← **新增**
- Create: `backend/knowledge/munger/speeches/practical-thought-about-practical-thought.md` ← **新增**
- Create: `backend/knowledge/munger/speeches/academic-economics.md` ← **新增**

**每篇演讲摘要结构（增强版）：**

```markdown
---
title: "[演讲名称]"
category: "speech"
author: "munger"
date: "YYYY-MM-DD"
venue: "地点"
original_title: "English title"
sources: ["Poor Charlie's Almanack, Talk #X"]
tags: []
summary: ""
---

# [演讲名称]

## 背景
[为什么这次演讲重要，在什么场合]

## 核心论点概要
[用 500 字概括全篇核心思想]

## 逐段精华
### 第一部分: [主题]
[关键论述 + 原文引用]

### 第二部分: [主题]
[关键论述 + 原文引用]

...

## 关键语录（10-15条）
> "引用1" — 来源
> "引用2" — 来源

## 思维模型应用
[演讲中涉及了哪些思维模型]

## 投资启示
[可以从中提取的投资原则]

## 延伸阅读
[相关书籍、论文、其他演讲]
```

### 新增演讲详细内容要点

**"选股的艺术" (The Art of Stock Picking)**
- 来自《穷查理宝典》
- 如何用多学科思维筛选股票
- 彩马赌注理论（pari-mutuel system）
- 效率市场 vs 价值投资者的优势
- 耐心等待"肥球"

**"关于实际思维的实际思考" (Practical Thought About Practical Thought)**
- 可口可乐案例研究：如何从零构建一个 $2 万亿品牌
- 多学科思维的实战应用
- 从物理学、心理学、数学综合分析

**"学院派经济学的不足" (Academic Economics)**
- 批评经济学的假设前提
- "物理学嫉妒"
- 行为经济学的重要性
- 对MBA教育的批评

---

## Task 5: 芒格投资案例（8篇）

**从原有 3 篇扩充为 8 篇。**

**Files:**
- Create: `backend/knowledge/munger/cases/costco.md`
- Create: `backend/knowledge/munger/cases/byd.md`
- Create: `backend/knowledge/munger/cases/daily-journal.md`
- Create: `backend/knowledge/munger/cases/berkshire-hathaway.md` ← **新增** (芒格对伯克希尔的贡献)
- Create: `backend/knowledge/munger/cases/sees-candies.md` ← **新增** (芒格推动的收购)
- Create: `backend/knowledge/munger/cases/wells-fargo.md` ← **新增** (芒格的独立分析)
- Create: `backend/knowledge/munger/cases/coca-cola.md` ← **新增** (USC演讲中的分析)
- Create: `backend/knowledge/munger/cases/li-lu-partnership.md` ← **新增** (芒格与李录的合作)

### 新增案例详细内容要点

**伯克希尔·哈撒韦 — 芒格的贡献**
- 将巴菲特从烟蒂股投资者转变为优质企业投资者
- "以合理价格买入优秀企业，远胜于以便宜价格买入平庸企业"
- 保险浮存金策略的共同设计
- 芒格在伯克希尔决策中的否决权

**喜诗糖果 — 芒格推动的关键收购**
- 1972年巴菲特犹豫不决（价格太高）
- 芒格说服巴菲特为品牌溢价付费
- 这笔投资改变了巴菲特一生的投资哲学
- 后续产生的现金流支撑了更多收购

**李录与喜马拉雅资本**
- 芒格投资李录的基金
- 对中国市场的独特看法
- BYD 投资即通过李录介绍
- 芒格对中国经济的长期信心

---

## Task 6: Wesco Financial 信件精华

**Files:**
- Create: `backend/knowledge/munger/letters/wesco-index.json`
- Create: `backend/knowledge/munger/letters/wesco-highlights.md`

**内容要点：**
- 1983-2011 年精选年份的核心观点
- 芒格独立的投资思考（不同于伯克希尔致股东信的巴菲特风格）
- 对特定行业的深度分析
- 对社会问题的看法

---

## Task 7: Daily Journal 年度股东会精华

**Files:**
- Create: `backend/knowledge/munger/interviews/daily-journal/index.json`
- Create: `backend/knowledge/munger/interviews/daily-journal/best-of-dj-meetings.md`
- Create: 至少 5 个代表性年份的详细 Q&A 摘要

**内容要点：**

| 年份 | 关键主题 |
|------|---------|
| 2014 | 首次公开的 DJ 年度会，芒格论中国 |
| 2016 | 对 Costco 的深度评价 |
| 2017 | 人工智能和科技的看法 |
| 2019 | 对比特币的著名批评 |
| 2020 | 新冠疫情中的思考 |
| 2021 | SPAC 和市场投机的批评 |
| 2022 | 通货膨胀和利率上升 |
| 2023 | 最后一次公开的深度问答（芒格99岁） |

---

## Task 8: 芒格人生时间线

**Files:**
- Create: `backend/knowledge/munger/timeline.json`

```json
{
  "timeline": [
    {"year": 1924, "event": "出生于内布拉斯加州奥马哈", "category": "personal"},
    {"year": 1943, "event": "从密歇根大学辍学参加二战", "category": "personal"},
    {"year": 1946, "event": "进入哈佛法学院（未完成本科学位直接录取）", "category": "education"},
    {"year": 1948, "event": "哈佛法学院毕业，加入律所", "category": "career"},
    {"year": 1953, "event": "离婚，经历人生低谷", "category": "personal"},
    {"year": 1955, "event": "一只眼睛因白内障手术失败失明", "category": "personal"},
    {"year": 1959, "event": "首次与巴菲特见面（通过共同朋友 Davis 家族）", "category": "personal"},
    {"year": 1962, "event": "成立 Wheeler, Munger & Company 投资合伙企业", "category": "career"},
    {"year": 1962, "event": "开始涉足房地产开发", "category": "career"},
    {"year": 1972, "event": "推动巴菲特收购喜诗糖果", "category": "investing"},
    {"year": 1975, "event": "关闭投资合伙企业（14年复合年化19.8%）", "category": "career"},
    {"year": 1978, "event": "正式成为伯克希尔·哈撒韦副董事长", "category": "career"},
    {"year": 1983, "event": "成为 Wesco Financial 董事长", "category": "career"},
    {"year": 1986, "event": "哈佛大学演讲 '如何让自己的生活悲惨'", "category": "speech"},
    {"year": 1994, "event": "USC商学院演讲 '论普世智慧'", "category": "speech"},
    {"year": 1995, "event": "发表 '人类误判心理学' 演讲", "category": "speech"},
    {"year": 2005, "event": "发表修订版 '人类误判心理学'（收录于《穷查理宝典》）", "category": "speech"},
    {"year": 2008, "event": "通过李录投资比亚迪", "category": "investing"},
    {"year": 2014, "event": "Daily Journal 年度股东会开始公开直播", "category": "career"},
    {"year": 2023, "event": "11月28日去世，享年99岁", "category": "personal"}
  ]
}
```

---

## Task 9: 核心语录库（80+ 条）

**Files:**
- Modify: `backend/knowledge/shared/quotes/by-topic.json`
- Modify: `backend/knowledge/shared/quotes/by-source.json`

**按主题分类：**

| 主题 | 数量 | 示例 |
|------|------|------|
| inversion | 10 | "Invert, always invert." |
| mental-models | 10 | "You've got to have models in your head." |
| psychology | 10 | "The psychology of misjudgment is a terribly important thing to learn." |
| investing | 10 | "The big money is not in the buying and selling, but in the waiting." |
| wisdom | 8 | "Spend each day trying to be a little wiser than you were when you woke up." |
| character | 8 | "The safest way to get what you want is to try to deserve what you want." |
| avoiding-stupidity | 6 | "It is remarkable how much long-term advantage people like us have gotten by trying to be consistently not stupid." |
| reading | 5 | "In my whole life, I have known no wise people who didn't read all the time — none, zero." |
| simplicity | 5 | "Take a simple idea and take it seriously." |
| criticism | 8 | "I think that one should recognize reality even when one doesn't like it; indeed, especially when one doesn't like it." |

---

## Task 10: 芒格推荐书单

**Files:**
- Create: `backend/knowledge/munger/recommended-reading.json`

**芒格公开推荐或频繁引用的书籍（完整清单，约 40 本）：**

| 类别 | 书名 | 作者 | 芒格评价/引用 |
|------|------|------|-------------|
| **心理学** | Influence | Robert Cialdini | "改变了我的人生" |
| **心理学** | Thinking, Fast and Slow | Daniel Kahneman | 认知偏误的科学版本 |
| **心理学** | The Psychology of Persuasion | Robert Cialdini | 同上 |
| **传记** | Benjamin Franklin: An American Life | Walter Isaacson | 效仿 Franklin 的理性传统 |
| **传记** | Titan (洛克菲勒传) | Ron Chernow | 资本家的典范 |
| **传记** | Einstein: His Life and Universe | Walter Isaacson | 独立思考的典范 |
| **科学** | The Selfish Gene | Richard Dawkins | 进化论模型 |
| **科学** | Guns, Germs, and Steel | Jared Diamond | 宏观历史思维 |
| **科学** | The Blind Watchmaker | Richard Dawkins | 进化论 |
| **经济学** | The Wealth of Nations | Adam Smith | 经济学基础 |
| **经济学** | Thinking Strategically | Dixit & Nalebuff | 博弈论 |
| **投资** | The Intelligent Investor | Benjamin Graham | 价值投资圣经 |
| **投资** | Security Analysis | Graham & Dodd | 证券分析基础 |
| **投资** | Common Stocks and Uncommon Profits | Philip Fisher | 成长投资 |
| **历史** | The Lessons of History | Will & Ariel Durant | 历史模型 |
| **哲学** | Letters from a Stoic | Seneca | 斯多葛哲学 |
| **数学** | Probability Theory | Jaynes | 贝叶斯推理 |
| **商业** | Only the Paranoid Survive | Andy Grove | 竞争战略 |
| **商业** | Built to Last | Collins & Porras | 持久优秀企业 |
| ... | ... | ... | ... |

---

## Task 11: 芒格投资合伙企业业绩记录

**Files:**
- Create: `backend/knowledge/munger/partnership-record.md`

**内容：**
- Wheeler, Munger & Company (1962-1975)
- 14 年复合年化收益：19.8%（vs 道琼斯 5.2%）
- 投资风格：集中投资、逆向投资
- 1973-1974 年的严重回撤（-31.9% 和 -31.5%）但最终复苏
- 芒格为什么决定关闭合伙企业
- 与巴菲特合伙企业的比较

---

## Task 12: 提交

```bash
git add .
git commit -m "feat: phase 4 - comprehensive munger knowledge (10 philosophy, 50+ mental models, 25 biases, 8 cases, 80+ quotes)"
```

---

## Review 检查清单

- [ ] 10 篇哲学文档内容完整，每篇 1500-3000 字
- [ ] 50+ 个思维模型覆盖 10 大学科
- [ ] 25 种认知偏误各有独立详细文档（非简单列表）
- [ ] 每个模型/偏误都有"投资应用"部分
- [ ] 6 篇演讲深度摘要完成，每篇 2000+ 字
- [ ] 8 篇案例遵循统一增强版模板
- [ ] Daily Journal 10 年精华覆盖
- [ ] 80+ 条语录全部有英文原文、中文翻译、精确来源
- [ ] 推荐书单完整（40+本）
- [ ] 人生时间线关键事件准确
- [ ] 所有文档 frontmatter 格式正确，`related` 字段形成知识网络
- [ ] 思维模型之间的交叉引用完整（如心理学偏误 → 投资决策 → 案例）
- [ ] `index.json` 索引已更新，覆盖全部新增内容
