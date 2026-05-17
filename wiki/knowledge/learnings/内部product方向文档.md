# 内部 Product 方向文档（Draft v0.1）

# 主题

**我们要做什么：从通用聚合入口，走向面向生产环境的 Agent Capability Layer**

---

这份文档不是产品 PRD，也不是路线图细节。

它的目标是统一团队对下面几个问题的理解：

# 1. 这份文档的目的

1. 我们到底在做什么，不做什么
2. 我们和 Hermes / 通用 Agent Gateway 的关系是什么
3. 为什么我们要从“聚合”走向“能力层”
4. 我们应该优先做哪些方向，避免哪些方向
5. 接下来产品判断的标准是什么

---

# 2. 背景与上下文

现在市场上开始出现一类产品：

它们面向 agent，提供统一的模型 / 工具 / 执行能力接入，某种意义上是在做 **agent gateway**。

Hermes 看起来也在往这个方向走。按照目前我们看到的公开方向，类似能力包括：

- Web scraping
- Browser automation
- Image generation
- Cloud terminal backend
- Text-to-speech

这说明一个趋势已经很明确：

> **“为 agent 提供统一 access 层” 这件事，会越来越成为标准配置。**
> 

所以我们不能只停留在：

- 聚合更多 API
- 接更多 provider
- 做另一个入口层

如果只是这样，我们很容易变成：

- 同质化竞争
- 被接口数量和价格比较
- 缺乏长期差异化
- 难以建立毛利和壁垒

---

# 3. 我们的核心判断

我们的判断是：

## 3.1 通用 access layer 会越来越商品化

模型聚合、通用工具聚合、统一 API 入口，这些能力很重要，但长期看会越来越接近平台标配。

也就是说，用户最终不会只为“接得上”付费，

而会更愿意为“能稳定上线生产”付费。

---

## 3.2 下一层更有价值的是 production-grade capability layer

真正稀缺的不是 access，而是：

- 标准化的 skill
- 生产级可靠性
- 成本与权限治理
- 全链路 tracing
- 更适合 agent 调用的能力抽象
- 更垂直、更高价值的 workflow 支撑

所以我们的方向不是只做 “another gateway”，而是：

> **做面向生产环境的 Agent Capability Layer**
> 

---

# 4. 我们的定位

## 4.1 一句话定位

**我们不是另一个通用 Agent Gateway。我们在做的是面向生产环境的 Agent Capability Layer。**

---

## 4.2 更完整的版本

我们不仅聚合模型和工具，还要把它们封装成：

- agent-ready skills
- 可路由的能力单元
- 可观测的调用链
- 可治理的成本与权限系统
- 可稳定运行的生产组件

如果通用 gateway 解决的是 **“怎么接入”**，

我们解决的是 **“怎么稳定上线生产”**。

---

# 5. 我们和 Hermes / 通用 Agent Gateway 的关系

## 5.1 不是完全对立，也不是简单跟随

我们和 Hermes 处于相近的大方向里：都在面向 agent 构建基础设施。

但产品重心不同。

---

## 5.2 Hermes 类方向更像什么

可以理解为更偏：

- 通用接入层
- 广覆盖的 agent primitives
- 平台型 gateway
- 解决 access abstraction

这类平台的重要性毋庸置疑，而且会形成市场教育。

---

## 5.3 我们更像什么

我们更偏：

- 生产级能力层
- 更细颗粒度的 skill 抽象
- 更强的 reliability / routing / fallback
- 更完善的 usage / cost / policy / tracing
- 更垂直、更高价值的 domain capability

所以内部要统一一个认知：

> **Hermes 类产品帮助定义 agent access layer；我们要补的是 production-grade capability infrastructure。**
> 

---

# 6. 为什么“能力层”比“API 聚合层”更有价值

## 6.1 API 聚合卖的是 access

用户买的是：

- 某个接口能用
- 某个模型能调
- 某个 provider 能接

这类价值存在，但可替代性强。

---

## 6.2 能力层卖的是 managed capability

用户买的是：

- 标准化后的 skill
- 稳定性
- 输出结构化
- fallback
- 预算控制
- 生产可观测性
- 更少的集成工作量
- 更快上线业务

这意味着我们不是卖原材料，而是在卖：

> **可被 agent 可靠使用的生产组件**
> 

---

## 6.3 对商业上的意义

能力层不保证一定高利润，但它提供了更强的定价权。

关键不在于“可以直接加价”，而在于：

- 你提供了更高层的价值
- 你减少了用户的工程和维护成本
- 你把多个底层能力整合成可直接使用的结果单元
- 你降低了用户上线 agent 的复杂度

**因此，我们有机会从：**

- **raw API pricing**

**升级到：**

- **managed capability pricing**

**长期再往：**

- **workflow / outcome pricing**

---

# 7. 我们不应该做什么

这是最关键的一部分之一。

## 7.1 不应该把自己定义成“另一个 gateway”

如果我们对外或对内仍然主要说：

- 我们也做 gateway
- 我们也聚合模型
- 我们也支持很多 API

那么我们会自动陷入：

- 功能比较
- 价格比较
- provider 列表比较
- 谁接得更多的比较

这不是我们应该停留的层次。

---

## 7.2 不应该优先去卷最通用的 agent primitives

例如下面这些方向，从长期看大概率会变成平台标配：

- 通用 web scraping
- 通用 browser automation
- image generation
- TTS
- cloud terminal
- 基础网页浏览控制

不是说这些不能接，而是说它们不应成为我们的主战略重心。

原因是：

1. 通用性强，平台容易覆盖
2. 差异化弱
3. 容易卷接口数量和价格
4. 很难形成我们自己的领域壁垒

---

## 7.3 不应该只做“很多 skills 的列表”

我们不能停留在：

- 有很多工具
- 有很多 skill
- 有很多 provider

因为“技能多”不是战略。

真正的问题是：

> **这些 skills 最终服务的是哪一类 agent，解决的是哪一类高价值工作流？**
> 

---

# 8. 我们应该做什么

## 8.1 构建 production-grade capability layer

这是第一层。

我们要把模型和工具变成：

- 标准化 skill interface
- 稳定的 agent-ready capability
- 内建 retry / timeout / fallback 的能力单元
- 带 usage / cost / latency metadata 的可观测组件
- 可策略化控制的生产对象

这部分是我们和“普通聚合层”的本质区别。

---

## 8.2 在高价值垂直能力上做深

这是第二层。

我们不主打最通用的能力，而是重点投入：

- Web3
- payment layer
- market intelligence
- social + onchain + search 的组合能力
- 特定 agent workflow 所需的深层技能

这部分是我们和“通用平台”的核心差异来源。

---

# 9. 我们的差异化：两层结构

## 第一层差异：产品基础设施层

我们比通用 gateway 更强调：

- production readiness
- routing
- fallback
- observability
- budget control
- policy / auth / project isolation
- agent-ready schema

---

## 第二层差异：垂直能力层

我们比通用 gateway 更强调：

- Web3-specific skills
- payment-native abilities
- market intelligence capabilities
- 复杂多源数据的统一抽象
- 适合高价值 agent workflow 的技能组合

---

# 10. 我们当前最可能成立的方向

基于现有讨论，我们最值得继续聚焦的，不是“万能 agent 平台”，而是下面几类方向。

---

## 10.1 Web3 Research Agent Infrastructure

### 目标

为 Web3 / crypto 研究型 agent 提供核心能力层。

### 可包含能力

- 链上数据查询
- 协议 / 钱包 / token entity 识别
- 社交信号获取
- 市场数据
- prediction market 信息
- 网页与新闻检索
- 多源结果融合
- 结构化 research 输出

### 价值

- 为研究型 agent 提供高信号输入
- 支持投研、监控、市场洞察
- 比通用 search/browser skill 更有领域深度

---

## 10.2 Agentic Payment Infrastructure

### 目标

围绕支付层和可编程结算，支持 agent 自主调用与商业闭环。

### 可包含能力

- x402 payment layer
- usage metering
- wallet/payment routing
- settlement abstraction
- API 付费调用能力
- 支付权限与风控约束

### 价值

- 让 agent 不只是“会思考和调用”，而是“能支付和结算”
- 这类能力具备极强产品想象空间
- 有机会成为 agent economy 的关键中间层

---

## 10.3 Crypto / Market Intelligence Capability Layer

### 目标

围绕高价值市场信息工作流做能力抽象。

### 可包含能力

- search
- social data
- market feeds
- prediction markets
- event/entity linking
- 情绪与叙事识别
- 链上与链下联合分析

### 价值

- 支撑高频高价值决策流程
- 可以服务研究、交易辅助、监控、信息聚合类 agent
- 更接近“结果导向型 capability”

---

# 11. 我们应该如何理解“skills”

## 11.1 skill 不是一个 API wrapper

skill 不应只是：

- 把某个第三方 API 接一下
- 改个名字
- 暴露给 agent

真正的 skill 应该至少具备：

- 明确输入输出 schema
- 面向 agent 的参数设计
- 稳定错误处理
- 结果清洗/融合/标准化
- 成本与耗时透明
- 能接入 tracing / policy / routing 系统

---

## 11.2 一个 skill 值不值得做，要看五件事

### 1. 会不会很快被通用平台标配化？

如果会，慎重。

### 2. 有没有明确的领域门槛？

如果有，值得做。

### 3. 能不能进入高价值 workflow？

如果能，优先级更高。

### 4. 能不能带来更高客单价/粘性？

如果能，更有战略价值。

### **5. 用户买的是功能还是结果？**

**越接近结果，越值得做。**

---

# 12. 产品原则

下面这些可以作为后续产品设计判断原则。

## 12.1 Production-first

默认按生产环境要求设计，而不是按 demo 设计。

包括：

- timeout
- retry
- fallback
- tracing
- usage metering
- policy enforcement

---

## 12.2 Agent-native

能力设计要天然适合 agent 调用，而不是只适合人类开发者手写集成。

包括：

- 清晰 schema
- structured output
- 标准错误语义
- 编排友好
- 能力可组合

---

## 12.3 Domain-deep, not horizontally broad

优先做深，~~不优先做广。~~

在 Web3 / payment / market intelligence 上做深，比在所有通用能力上做浅更重要。

---

## 12.4 Control and observability are product features

预算、权限、路由策略、调用链追踪，不是附属功能，而是核心产品能力。

---

## 12.5 Skills should compose into workflows

单个 skill 的意义有限，重要的是多个 skill 能否组合成高价值 agent workflow。

---

# 13. 我们的产品边界

## 13.1 我们优先投入的

- Agent capability abstraction
- reliability / fallback / policy
- usage / cost / tracing
- Web3 skills
- payment-related capabilities
- market intelligence skills
- agent-ready schema / orchestration integration

---

## 13.2 我们可以接入但不主打的

- 通用 scraping
- 通用 browser
- image generation
- TTS
- terminal-like generic execution

这些能力可以作为生态兼容层存在，

但不应成为我们战略叙事中心。

---

## 13.3 我们暂时不做的

除非未来有非常明确的业务拉动，否则不建议做：

- 面向所有场景的万能 agent OS
- 全品类通用工具市场
- 为了“看起来完整”而拼很多弱相关能力
- 缺乏差异化的广覆盖型 primitives

---

# 14. 我们的商业逻辑

## 14.1 从 reselling 到 managed capabilities

我们的商业升级路径应该是：

### 阶段 1

聚合 access，验证基础流量与用户需求

### 阶段 2

把高价值 API 抽象成 managed capability

- 增强 schema
- 增强 reliability
- 增强 observability
- 增强 control

### 阶段 3

围绕明确 agent workflow 做更高层封装

- research
- monitoring
- execution
- payment-enabled automation

---

## 14.2 为什么这条路更有机会形成利润空间

因为我们提供的不是单次调用，而是：

- 工程复杂度减免
- 结果质量提升
- 生产运行保障
- 高价值 workflow 的基础能力

所以我们的目标不是简单加价，而是：

> **获得基于价值的定价能力**
> 

---

# 15. 接下来产品判断的核心问题

以后每做一个功能，都应该先问：

## 15.1 这是在增强 access，还是在增强 production capability？

如果只是 access，价值有限。

如果能增强 production capability，优先级更高。

---

## 15.2 这个功能会成为通用平台标配吗？

如果很快会商品化，就不应作为主战略投入。

---

## 15.3 这个功能是否强化了我们的 Web3 / payment / market intelligence 优势？

如果没有，要谨慎。

---

## 15.4 这个功能是否能进入明确 workflow？

如果不能进入工作流，只是工具列表里的一个点，战略意义较弱。

---

## 15.5 这个功能能否增加定价权、留存或集成壁垒？

如果不能，优先级应下降。

---

# 16. 当前建议的战略表达

## 内部表达

**我们不把自己定义为另一个通用 Agent Gateway，而是面向生产环境构建 Agent Capability Layer。我们会在 production readiness 上做深，并在 Web3、payment 和 market intelligence 等高价值垂直能力上建立差异化。**

---

## 对外表达

**If general-purpose agent gateways focus on access, we focus on production readiness and domain-specific capabilities for high-value agent workflows.**

中文版：

**如果通用型 agent gateway 解决的是接入问题，我们解决的是生产可用性，以及面向高价值工作流的垂直能力问题。**

---

# 17. 结论

我们接下来的产品方向，不应该是：

- 做另一个更全的 gateway
- 做更多通用 skill
- 和大平台比谁覆盖更广

而应该是：

1. **把能力层做成 production-grade**
2. **把 skills 做成 agent-ready**
3. **把差异化聚焦到 Web3 / payment / market intelligence**
4. **从“很多 API”走向“少量但高价值的能力组合”**
5. **最终服务清晰的 agent workflow，而不是只堆技能列表**

---

# Claude / Hermes / OpenClaw 方向区别

| System | More Native Abstraction | What it emphasizes |
| --- | --- | --- |
| Claude | Tool / function use | Schema-based tool calling, runtime invocation |
| Hermes | Skill + memory + workspace | Agent capability packaging, reusable skills, persistent agent environment |
| OpenClaw | Agent runtime + tools/skills | Autonomous execution environment, local action loop, extensible task abilities |

Claude 官方文档明确把重点放在 tools 和 input schema 上。([docs.anthropic.com](https://docs.anthropic.com/en/docs/agents-and-tools/tool-use/overview?utm_source=openai))

Hermes 公开仓库与生态项目则明显把 skills 作为一等对象，支持扫描、列出、迁移和管理 skills。([github.com](https://github.com/outsourc-e/hermes-workspace?utm_source=openai))

关于 OpenClaw，这里更多是基于其生态项目描述做的归纳：它看起来更像强执行能力的 agent runtime，再叠加 skills / MCP / workspace 扩展。([github.com](https://github.com/freddy-schuetz/n8n-claw?utm_source=openai))

Challenged 观点 （供讨论）

---

---

---

这份文档和我们刚才构建的叙事有**根本性冲突**，不是细节调整的问题。在同意或反对之前，先把冲突讲清楚，然后我给出判断。

---

## 核心冲突：这份文档把 AIsa 从 infrastructure 层拉到了 application 层

我们刚才的叙事：

- AIsa 是 **resource + ledger layer**
- Skills 是 **reference implementation**，KPI 是驱动底层 API 调用
- Settlement 是终局护城河
- 横向做，不做垂直 agent

这份文档的叙事：

- AIsa 是 **Agent Capability Layer**
- Skills 是**产品本身**，靠 managed capability pricing 获得定价权
- 垂直做深：Web3 / payment / market intelligence 三个方向
- 从 raw API pricing → managed capability pricing → **workflow / outcome pricing**

这两条路径互斥，不是互补。选哪一条决定了 AIsa 是什么公司。

---

## 这份文档的四个结构性问题

### 1. 和分发渠道直接竞争

文档把 AIsa 定位成"补 Hermes / OpenClaw 没做好的 production-grade capability 层"。

但 **OpenClaw 是我们的主要用户获取渠道**——我们在 ClawHub 发布 skills，Clawdbot 社区是早期 agent 用户来源。Hermes 如果在做类似事情，也是潜在分发方。把自己定位成"比他们更好的 capability layer"，等于把分发渠道变成竞品。

Visa 的成功前提之一是它**从不发卡也不做 POS**。一旦 AIsa 变成 capability provider，OpenClaw / Hermes / Claude Code 就没理由再让它在自己的 marketplace 上放 skill，因为你在抢他们用户的钱包。

### 2. 完全放弃了 Ledger / Settlement 论点

通读全文，payment 被降级为**三个垂直方向之一**（"Agentic Payment Infrastructure"），和 Web3 research、market intelligence 并列。

我们之前确立的核心论点——**metering ledger 是 settlement 的前置条件，settlement 是终局护城河**——在这份文档里完全消失了。如果采用这份文档的叙事，AIsa 不再是"Visa for agent economy"，而是"Web3 + payment + market intelligence 三个方向的 skill provider"。

这是估值模型的巨大降级。前者支撑 $400M 估值地板的是"rail 的 optionality"，后者只能按垂直 SaaS 估值（3-5 个垂直方向的 revenue multiple，没有 network effect premium）。

### 3. "Managed capability pricing 获得定价权"对 infrastructure play 是反的

文档假设"越往上游，定价权越强"。这对 SaaS 对，对 infrastructure 是反的。

- Stripe 不做 managed capability pricing，它收 2.9% + 30¢——**价值在 volume × small take rate × network effect**
- Cloudflare 不做 workflow pricing，它按 bandwidth / request 收——**价值在 ubiquity**
- Visa 一笔交易赚几个 bp——**价值在几乎所有交易都经过它**

Infrastructure 的定价权**不来自 "我提供更高层价值所以收更多"**，而来自**"所有调用都必须经过我所以可以收一点点但规模巨大"**。

文档说的"从 raw API → managed capability → workflow/outcome"是**应用层 SaaS 的升级路径**，不是 infrastructure 的路径。沿这条路走，AIsa 最终会和 OpenAI、Anthropic 的 agent 产品、以及所有垂直 agent 公司直接竞争——这是红海。

### 4. 把赌注压在三个波动性极高的垂直上

Web3、payment skills、market intelligence 都是高波动方向。选任何一个做深都是一次押注。同时做三个，意味着资源分散 + 多次押注失败风险叠加。

Infrastructure 的精髓是**保持中立以穿越 vertical 的起落**。2021 年谁押 NFT infrastructure，2023 年都难。但 AWS、Stripe、Cloudflare 穿越了所有周期——因为它们不属于任何一个垂直。

---

## 文档里确实对的部分（但被错误地提升成了战略）

- **Production-grade reliability（retry / fallback / timeout / observability）**——这是对的
- **Agent-ready schema / structured output / error semantics**——这是对的
- **Usage / cost / policy / tracing**——这是对的

但这些是**基础设施产品的 table stakes，不是战略**。Stripe 很可靠；没人因为"Stripe 可靠"把它叫做 capability layer。这些是我们作为 infrastructure 必须做好的**质量标准**，不是我们区别于别人的**定位**。

文档把"做好基础质量"和"战略定位"混为一谈了。这是一个普遍的 product team 错误：把"我们要把产品做好"包装成"我们要做不一样的产品"。

---

## 我的判断

这份文档如果是团队内部在讨论，方向需要被明确纠正。它实质上是在提议 AIsa **放弃 infrastructure 定位，转型成垂直 agent capability 公司**——这会：

1. 放弃 $400M 估值地板的底层叙事
2. 和最重要的分发渠道变成竞争关系
3. 把三个垂直方向的执行风险叠加到一家公司
4. 走进 application layer 红海，和 OpenAI / Anthropic 的 agent 产品正面竞争
5. 永久失去 ledger / settlement 作为 Visa-class 护城河的机会

**但文档提出的质量要求（reliability、schema、observability、cost control）要被吸收进来——作为 resource + ledger layer 必须达到的产品质量标准**，而不是战略方向。

---

## 下一步建议

如果这份文档来自团队内部，建议做一件事：**召开一次定位校准会议**，把下面两个问题摆在桌面上让团队选：

**问题 A**：AIsa 的长期终局是什么？

- 选项 1：Visa for agent economy（resource + ledger + settlement）
- 选项 2：Production-grade capability provider in Web3 / payment / market intelligence

**问题 B**：Skills 的 KPI 是什么？

- 选项 1：驱动底层 API consumption（skills 是 acquisition tool）
- 选项 2：Skill 自身的 MAU / 留存 / revenue（skills 是产品）

这两个问题选完，整个产品路线图会自动对齐。现在团队之所以能写出这份文档，可能是因为这两个问题从来没有被明确回答过，导致不同成员在往不同方向拉。

要不要我基于我们前面的叙事，写一个**简短的定位校准文档**（1-2 页），直接在内部用来对齐这两个问题？

@haonan

对于“Visa 的成功前提之一是它**从不发卡也不做 POS”
我有两个观点：**

- 这种商业模式，确实在过去的时代助推 visa 成功了支付行业的龙头平台。我们确实也需要 避免和 openclaw 和 hermes 的 capability 直接竞争，而是设法让他们帮我们引流
- 但是另一方面，visa 他收费比例再贵，依然不会被银联、web3 payment 等新兴的低成本高时效的 payment layer 取代。。。我们作为 agent infrastructure ecosystem里边的成员，我们需要考虑如何和其他的 agent infra 竞争，比如 skillboss这些。另外我认为有种赢家通吃的规律，top2 的巨头会垄断 80-90% 的市场～

完全放弃了 Ledger / Settlement 论点

- 这块看起来我对于 ledger settlement 理解不太够，一会儿开会这块我们要再了解下
- 

关于战略方向（或者往小了说是 product 方向）

- short team:
    - system reliability, model 、 api & skills ecosystem
    - business cooperation
    - 拉新，提升留存率
- long-term TBD
    - agent level:

人员+分工：

- Jordan
    - Business partnership
    - set up team
- Haonan:
    - software Infra lead
    - agent skills dev
    - researcher
- Tong:
    - agent lead
    - data analysis (TBD)
- Junior(mid level) software dev (Hiring WIP)
    - full stack dev
    - tech support
    - model & skills maintainer
    - internal support
- marketing & growth (TBD)
    - content developer