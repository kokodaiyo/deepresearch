<h1 align="center">DeepReseach Agent Harness</h1>

<p align="center">
  <strong>面向复杂研究任务的可恢复、多智能体、证据驱动 Agent Runtime</strong>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white">
  <img alt="React" src="https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black">
  <img alt="Neo4j" src="https://img.shields.io/badge/Neo4j-5.22-4581C3?logo=neo4j&logoColor=white">
  <img alt="Tests" src="https://img.shields.io/badge/tests-134%20passed-22A06B">
  <img alt="Evidence" src="https://img.shields.io/badge/evidence%20coverage-100%25-7C3AED">
</p>

<p align="center">
  <a href="#核心亮点">核心亮点</a> ·
  <a href="#系统架构">系统架构</a> ·
  <a href="#快速启动">快速启动</a> ·
  <a href="#测试与评测">测试与评测</a> ·
  <a href="#常用-api">API</a>
</p>

> 以可恢复的 **Agent Harness** 为运行底座，驱动 **Context → Plan → Execute → Report → Verify → Replan** 闭环，统一接入私域 GraphRAG 与 Web 搜索，并提供全量证据上下文压缩、持久化执行、实时可观测、受控自进化和系统化 Agent 评测能力。

系统关注的不只是“生成一篇报告”，而是让长时间、多步骤、强证据约束的 Agent 任务能够可靠执行、失败恢复、过程审计、结果验证和持续演进。

---

## 核心亮点

### 1. 可恢复 Agent Harness

Harness Runtime 将 DeepResearch、Fusion 和多智能体 Plan–Execute–Report 工作流统一封装为持久化执行协议：

- Session / Run 状态机管理会话与单次研究任务；
- Lease、版本化 Checkpoint 和幂等 ToolCall 防止重复副作用；
- Token、工具调用、并发数、重试次数和墙钟时间多维预算控制；
- 支持取消、澄清、中断恢复、错误分类重试和动态 Replan；
- Completion Contract 在 Run 完成前执行强制质量门禁。

#### 入门解读

- **名词扫盲：**Session 是容纳多轮消息的会话；Run 是一次新研究请求通常对应的任务，内含多个计划任务和工具调用。Lease 是限时执行权，Checkpoint 是可恢复的阶段存档，幂等 ToolCall 用于避免重试时重复记录或产生副作用；预算给 Token、时间、调用次数等设上限。
- **方法与目标：**Harness 用 Run 状态机、持久化检查点、租约和预算管理长任务；失败时按错误类型重试或重新规划，报告通过 Completion Contract 后才能标记完成。这样任务中断后有依据可恢复，也不会无限消耗资源。
- **追问细节：**Session 主要有 `active`、`archived` 和软删除状态，没有单独的转换表；Run 的状态与转换规则分别见 [contracts.py](src/deepresearch_agent/harness/contracts.py) 和 [state_machine.py](src/deepresearch_agent/harness/state_machine.py)。新问题通常创建一个 Run，重复提交或恢复暂停任务沿用原 Run。README 描述的 DeepResearch、Fusion、Plan–Execute–Report 是不同工作流，并非依次执行；当前创建 Run 的接口只开放 `deep_research` 和 `plan_execute_report`，Fusion 代码尚未接入该入口。

### 2. 闭环 Agent Loop

~~~mermaid
flowchart LR
    U([User Request]) --> C[Context Build]
    C --> P[Plan]
    P --> E[Execute]
    E --> R[Report]
    R --> V{Completion Contract}

    V -->|8/8 Pass| DONE([Verified Completion])
    V -->|Report defect| FIX[Targeted Repair]
    V -->|Evidence gap| RP[Dynamic Replan]
    V -->|Budget / permission blocked| FAIL([Honest Failure])

    FIX --> R
    RP --> P

    M[(Memory)] -. bounded context .-> C
    H[(Session History)] -. on-demand recall .-> C
    S[(Approved Skills)] -. procedural guidance .-> C
    T[[Tools / Workers]] <--> E
    EL[(Evidence Ledger)] --> R
    EL --> V

    classDef entry fill:#111827,color:#fff,stroke:#111827,stroke-width:2px;
    classDef stage fill:#EEF2FF,color:#312E81,stroke:#6366F1,stroke-width:1.5px;
    classDef decision fill:#FFF7ED,color:#9A3412,stroke:#F97316,stroke-width:2px;
    classDef success fill:#ECFDF5,color:#065F46,stroke:#10B981,stroke-width:2px;
    classDef failure fill:#FEF2F2,color:#991B1B,stroke:#EF4444,stroke-width:2px;
    classDef store fill:#F8FAFC,color:#334155,stroke:#94A3B8,stroke-dasharray: 5 4;

    class U entry;
    class C,P,E,R,FIX,RP stage;
    class V decision;
    class DONE success;
    class FAIL failure;
    class M,H,S,EL store;
~~~

Planner 将研究问题拆解为 DAG 任务图，Worker 在隔离状态中串行或并行执行，Coordinator 确定性归并结果；Reflection、缺口分析和矛盾检测用于修复局部失败，避免一次模型异常导致整条研究链路失效。

#### 入门解读

- **名词扫盲：**DAG 是没有循环依赖的任务图；Planner 负责拆题和安排先后顺序；Worker 是执行检索、研究或反思任务的执行器，不一定是独立的 ReAct Agent；Coordinator 负责调度与归并。并行时各任务使用隔离的状态副本，归并仍按计划顺序进行。Reflection 是执行中的局部检查，区别于报告完成前的最终门禁。
- **方法与目标：**本次 Run 先准备上下文，再规划、执行、写报告和验证。Execute 收集结果与证据，Report 根据证据写章节与引用；验证通过才完成，报告缺陷可定向修复，证据不足可重新规划和检索，预算或权限受阻则明确失败。这使局部问题可以局部处理。
- **追问细节：**Execute 可以调度多个任务，但不是“每个任务创建一个 Run 或一个长期驻留的 Agent”；默认串行，也可按依赖关系并行。Completion Contract 由程序化检查器汇总结果，报告一致性结果有时来自模型检查；失败后的 `repair_report`、`replan` 或 `fail` 由 `harness/recovery.py` 的规则及剩余预算决定，不由模型自由路由。图中的“8/8”是完整检查的示意：Evidence Card 覆盖项有覆盖数据时才加入。

### 3. 全量 Evidence Card 上下文工程

系统不精选或丢弃证据，而是将全部原始证据写入不可变 Evidence Ledger，再为每条证据生成可追溯的 Evidence Card：

- 原始证据完整保留，压缩卡始终回指稳定 evidence_id；
- 按报告章节路由相关 Card，避免每章重复注入全部原文；
- 章节超预算时执行分批 Map、Digest 和递归 Reduce；
- 阶段预算为报告和验证预留 Token；
- 全量证据附录与覆盖门禁确保任何证据都不会被静默遗漏。

| 上下文工程指标 | 优化效果 |
|---|---:|
| 累计上下文暴露量 | **↓ 93.58%** |
| 跨章节重复注入 | **↓ 80.00%** |
| 单章节最大证据上下文 | **↓ 97.48%** |
| 真实链路 LLM Token | **↓ 19.23%** |
| 全量证据覆盖率 | **100%** |

> 固定条件：58 条证据、5 个章节，原始证据完整保留。详见 [上下文冗余优化评测报告](docs/CONTEXT_REDUNDANCY_EVALUATION_REPORT.md)。

#### 入门解读

- **名词扫盲：**Evidence Ledger 是本次 Run 的证据台账，登记稳定 `evidence_id`、来源、摘要和哈希；Evidence Card 是一条检索结果的短卡，包含摘要、主题、主张与原证据 ID。Token 衡量模型输入规模；Digest 是一批卡片的更短摘要，Map/Reduce 是分批处理再归并。
- **方法与目标：**每条证据制卡后，先参考报告大纲给出的证据 ID，再按卡片主题、标题、摘要与章节标题、简介的词语重合度分配章节；超出章节预算时分批生成 Digest，并在必要时继续压缩。覆盖门禁核对台账、卡片、章节处理和证据索引中的 ID，目标是减少重复模型输入，同时保留每条证据的去向。
- **追问细节：**Ledger 的 SQLite 记录主要是证据摘要与来源元数据，不是完整原文或卡片表；Web 原始响应另存 Artifact，私域资料位于图谱等来源。写作阶段主要读取 Card/Digest，卡上的 ID 可追溯来源，但不会自动按 ID 回读原文。卡片制到一半崩溃时，新卡片可能只在内存中；恢复后可从已保存的执行证据重新生成，不能保证从中断的那一张接着制卡。完整证据索引可单独查看，不要求报告正文逐字展示全部证据。

### 4. 持久化与全链路可观测

- SQLite 持久化 Session、Message、Run、Plan、Task、ToolCall、Evidence、Contract、Checkpoint、Memory、Skill 与审计记录；
- SSE 实时推送阶段变化、任务开始、工具输出、证据入账、报告生成和验证结果；
- “白板”按时间线展示每轮对话、AI 回复、Run 事件、工具参数与完整输出；
- 服务重启后可从 Checkpoint 恢复，并通过 Durable Event Replay 补齐前端进度；
- Evidence Ledger 打通“检索来源 → 工具调用 → 任务 → 报告引用 → 验证门禁”证据链。

#### 入门解读

- **名词扫盲：**持久化是把状态写入数据库或文件，使进程退出后仍可读取；SSE 是服务端持续向浏览器推送事件的 HTTP 连接；Durable Event Replay 是断线重连后按事件 ID 补读漏掉的进度。白板是查看消息、事件和工具记录的时间线。
- **方法与目标：**SQLite 保存任务状态、检查点、事件和证据元数据，Artifact Store 保存报告等文件；后端先记录事件，再经 SSE 推送，前端可用游标重放。这样既能恢复任务，也能追查“某个结论来自哪次检索和工具调用”。
- **实现细节：**前端见 `frontend/src/hooks/useRunEvents.ts`，后端事件回放见 `backend/app/services/event_stream.py`。SSE 断线不等于 Run 失败；页面会重连并按事件 ID 去重，同时轮询 Run 状态。

### 5. 受控自进化

系统从验证通过的高质量 Run 轨迹中蒸馏 Skill Candidate，形成受控演进闭环：

~~~mermaid
flowchart LR
    A([Verified<br/>Trajectory]) --> B[Skill<br/>Distillation]
    B --> C{Lint & Safety}
    C -->|Reject| X([Rejected])
    C -->|Pass| D[Offline<br/>Evaluation]
    D -->|Regression| X
    D -->|Passed| E{Human<br/>Promote Gate}
    E -->|Hold| H([Candidate])
    E -->|Approve| F[(Versioned<br/>Skill Registry)]
    F --> G[Progressive Load]
    G --> I[Runtime Feedback]
    I -. new verified trajectory .-> A
    F -->|Rollback| PREV[Previous Version]

    classDef source fill:#111827,color:#fff,stroke:#111827;
    classDef process fill:#EEF2FF,color:#312E81,stroke:#6366F1;
    classDef gate fill:#FFF7ED,color:#9A3412,stroke:#F97316,stroke-width:2px;
    classDef success fill:#ECFDF5,color:#065F46,stroke:#10B981;
    classDef reject fill:#FEF2F2,color:#991B1B,stroke:#EF4444;
    classDef store fill:#F5F3FF,color:#5B21B6,stroke:#8B5CF6;

    class A source;
    class B,D,G,I,PREV process;
    class C,E gate;
    class F store;
    class H success;
    class X reject;
~~~

候选 Skill 在通过安全检查和离线评测前不会进入运行链；启用必须经过人工 Promote，支持版本管理和一键回滚。Skill 只沉淀程序性经验，不会扩大当前 Run 的信息源和工具权限。

#### 入门解读

- **名词扫盲：**Run 轨迹是问题、计划、工具调用、证据、失败与验证结果的过程记录；蒸馏是从中总结可复用步骤。Skill Candidate 是尚未启用的指导文件草稿，不是模型权重；Promote 是人工批准进入部署流程，回滚是切回已有旧版本。
- **方法与目标：**系统审阅轨迹并提出候选 Skill，先校验敏感内容和权限边界，再以评测案例比较使用与不使用候选时的结果；通过后仍需人工批准，并按 shadow、canary、active 阶段部署。目标是积累有效做法，同时避免未经验证的经验直接影响所有新 Run。
- **追问细节：**当前后台审阅流程也可分析失败或预算耗尽的 Run，并非只读成功轨迹；是否产生候选、是否通过评测、是否部署是不同步骤。Skill 只提供程序性指导，`evolution/skill_compiler.py` 会阻止它扩大本次 Run 已固定的信息源和工具权限。

### 6. Memory 与长会话上下文

- 持久化 Curated Memory 仅保存跨 Session 有价值的原子偏好、事实、决策或经验；
- 会话历史、Session Summary 与 FTS5 Episodic Recall 按需加载，不与长期 Memory 混为一体；
- Query Resolver 支持代词、省略和多轮追问消歧；
- Memory 有来源引用、容量上限、生命周期和人工确认门禁；
- 完整 AI 回复、研究报告、推理文本和研究证据不会被错误写入长期 Memory。

#### 入门解读

- **名词扫盲：**Curated Memory 是可跨 Session 复用的短小偏好、事实或决策；Session History 是原始对话，Session Summary 是长会话的压缩记录。FTS5 Episodic Recall 通过 SQLite 全文索引按需找旧对话片段；Query Resolver 利用近期消息理解“它”“那个”等省略指代。来源引用记录某条 Memory 从哪条消息或 Run 得来。
- **方法与目标：**新 Run 的 Context Builder 按需组合当前消息、近期对话、会话摘要、历史召回和已启用 Memory，并在上下文预算内取舍。长期记忆先作为候选，经内容策略、容量、过期时间及启用流程管理；完整 AI 回复、报告与证据仍留在各自的消息或证据存储中。目标是理解长会话和跨会话偏好，同时不把旧结论误当本轮研究证据。
- **追问细节：**当前 Query Resolver 主要靠指代词和最近几条消息组织上下文，不能保证消解所有歧义；不明确时可请求澄清。一个 Session 首次使用的 Curated Memory 会形成冻结快照，之后新增的 Memory 不会直接改写它。自动提取只从通过验证的 Run 的用户原消息提出候选，要求可回指原话，候选不会自动成为长期有效记忆。

### 7. Agent 评测与完成门禁

Completion Contract 对每个报告执行 8 项强制检查：

| 证据与主张 | 报告与来源 |
|---|---|
| Citation Integrity | Report Consistency |
| Claim Support | Required Sections |
| Evidence Card Coverage | Source Diversity |
| Minimum Evidence | Source Match |

评测系统直接读取持久化运行轨迹，统计：

- Verified / First-pass Completion Rate；
- Required Contract Pass Rate 与 Citation Validity；
- Recovery、Replan、Checkpoint Integrity 和重复副作用率；
- P50/P95 Latency、Tokens per Verified Run、Tool Calls per Run；
- Prefix Cache Hit Rate；
- 提供 Gold Evidence 时的 Precision@K、Recall@K、MRR、nDCG@K；
- 提供人工或独立 Judge 标签时的 Semantic Claim Support、Report Quality 与 Honest Failure Rate。

#### 入门解读

- **名词扫盲：**Completion Contract 是单个 Run 完成前的必过检查；评测指标则用于比较一批 Run 的整体表现。Precision@K、Recall@K、MRR、nDCG@K 衡量检索排序质量，需要 Gold Evidence（预先标好的正确证据）；语义支持率和报告质量需要人工或独立 Judge 标签。
- **方法与目标：**Harness 先核对证据数量、来源、引用、章节、一致性等，再允许 Run 进入 `completed`；系统评测读取持久化轨迹，统计完成率、恢复能力、成本和延迟。这样既能阻止单次不合格报告交付，也能比较修改前后的系统表现。
- **实现细节：**门禁主要由确定性代码执行，部分一致性结果可来自模型；“主张有有效引用”并不自动证明该引用在语义上支持主张。`evidence_card_coverage` 有覆盖数据时才加入检查，因此实际项数可能少于图示的八项；缺少 Gold Evidence 或 Judge 标签时，对应的检索与语义质量指标不能凭空计算。

---

## 系统架构

~~~mermaid
flowchart TB
    subgraph UI["Experience Layer · React Console"]
        direction LR
        CANVAS[Research Canvas]
        STREAM[Realtime SSE]
        WHITE[Whiteboard]
        MEMUI[Memory]
        SKILLUI[Skills]
    end

    subgraph API["Control Plane · FastAPI"]
        direction LR
        SESSION[Session API]
        SCHED[Run Scheduler]
        EVENT[Event Stream]
        EVALAPI[Evaluation API]
    end

    subgraph HARNESS["Agent Harness Runtime"]
        direction TB
        CORE[State Machine · Lease · Budget]
        RELIABILITY[Checkpoint · Recovery · Idempotency]
        GOVERNANCE[Completion Contract · Source Policy]
        OBS[Evidence Ledger · Audit Trail]
        CORE --> RELIABILITY --> GOVERNANCE --> OBS
    end

    subgraph INTELLIGENCE["Agent Intelligence"]
        direction LR
        subgraph RESEARCH["Multi-Agent Research"]
            PLAN[Planner]
            WORK[Worker DAG]
            REFLECT[Reflection]
            REPORT[Reporter]
            PLAN --> WORK --> REFLECT --> REPORT
            REFLECT -. retry / replan .-> PLAN
        end
        subgraph CONTEXT["Context & Evolution"]
            CTX[Context Builder]
            MEMORY[Curated Memory]
            RECALL[FTS5 Recall]
            SKILLS[Skill Registry]
            EVOLVE[Distill · Eval · Promote]
            MEMORY --> CTX
            RECALL --> CTX
            SKILLS --> CTX
            EVOLVE --> SKILLS
        end
    end

    subgraph DATA["Evidence & Data Plane"]
        direction LR
        WEB[(Tavily Web)]
        GRAPH[(Neo4j GraphRAG)]
        SQL[(SQLite)]
        ART[(Artifact Store)]
        VECTOR[(Faiss / Embeddings)]
    end

    UI -->|REST / SSE| API
    API --> HARNESS
    HARNESS --> RESEARCH
    HARNESS --> CONTEXT
    WORK --> WEB
    WORK --> GRAPH
    REPORT --> ART
    HARNESS <--> SQL
    GRAPH <--> VECTOR
    REPORT --> OBS
    OBS --> GOVERNANCE

    classDef layer fill:#0F172A,color:#fff,stroke:#0F172A,stroke-width:2px;
    classDef control fill:#E0F2FE,color:#075985,stroke:#0EA5E9;
    classDef runtime fill:#EEF2FF,color:#312E81,stroke:#6366F1,stroke-width:1.5px;
    classDef agent fill:#F5F3FF,color:#5B21B6,stroke:#8B5CF6;
    classDef data fill:#ECFDF5,color:#065F46,stroke:#10B981;

    class CANVAS,STREAM,WHITE,MEMUI,SKILLUI layer;
    class SESSION,SCHED,EVENT,EVALAPI control;
    class CORE,RELIABILITY,GOVERNANCE,OBS runtime;
    class PLAN,WORK,REFLECT,REPORT,CTX,MEMORY,RECALL,SKILLS,EVOLVE agent;
    class WEB,GRAPH,SQL,ART,VECTOR data;
~~~

## 信息源与研究工作流

每个 Run 冻结一种信息源，禁止执行过程中跨源污染：

- **graphrag**：私域文档、Chunk 向量检索、实体关系图和 Community 全局检索；
- **web**：Tavily 联网搜索；
- Memory 与历史对话仅用于理解问题，不可充当本轮研究证据。

支持三种工作流：

| 工作流 | 适用场景 |
|---|---|
| deep_research | 多轮搜索、推理和答案生成 |
| fusion | 多检索策略融合 |
| plan_execute_report | DAG 规划、多 Agent 执行、长报告生成与完成验证 |

## 技术栈

| 层 | 技术 |
|---|---|
| Agent / LLM | LangChain、LangGraph、OpenAI-compatible API |
| Harness | Python、Pydantic、异步状态机、Durable Event、Checkpoint |
| Retrieval | Tavily、Neo4j 5.22、APOC、GDS、Faiss、SentenceTransformers |
| Backend | FastAPI、SSE、SQLAlchemy、SQLite、Alembic |
| Frontend | React 18、TypeScript、Vite、TanStack Query、Motion |
| Deployment | Docker Compose、Nginx、Uvicorn |

---

## 快速启动

### 1. 环境要求

- Python 3.10 或 3.11
- Node.js 20 LTS
- Docker Desktop

### 2. 配置

~~~bash
cp .env.example .env
~~~

主要配置项：

| 配置 | 说明 |
|---|---|
| OPENAI_API_KEY | OpenAI 兼容 API 密钥；使用 Aihubmix 时填写 Aihubmix API Key |
| OPENAI_BASE_URL | 模型服务地址；当前示例为 `https://aihubmix.com/v1` |
| OPENAI_LLM_MODEL | 生成模型；当前示例为 `deepseek-v4.1-flash-1017` |
| OPENAI_EMBEDDINGS_MODEL | 向量模型；当前使用本地 Ollama 的 `bge-m3` |
| OPENAI_EMBEDDINGS_BASE_URL / OPENAI_EMBEDDINGS_API_KEY | 嵌入服务独立地址和密钥，不影响聊天模型配置 |
| TAVILY_API_KEY | Web 联网模式密钥 |
| NEO4J_URI / NEO4J_USERNAME / NEO4J_PASSWORD | 本地 Neo4j；Compose 中后端连接 `neo4j` 服务，用户名固定为 `neo4j`，密码需自行设置 |
| APP_DATABASE_URL | SQLite 数据库地址 |
| RUN_MAX_LLM_TOKENS / RUN_WALL_TIME_SECONDS | Harness 预算 |
| FRONTEND_PORT | 前端端口，默认 5173 |

完整选项见 [.env.example](.env.example)。

本地 BGE-M3 示例使用 Ollama 的 OpenAI 兼容接口。先安装并启动 Ollama，然后拉取模型：

~~~bash
ollama pull bge-m3
~~~

Docker Desktop 默认通过 `http://host.docker.internal:11434/v1` 访问宿主机 Ollama；如果后端直接在本机运行，将 `.env` 中的 `OPENAI_EMBEDDINGS_BASE_URL` 改为 `http://localhost:11434/v1`。嵌入端点必须提供 OpenAI 兼容的 `/embeddings` API。BGE-M3 输出固定为 1024 维。更换 embedding 模型后，请重新向量化已有数据，避免新查询向量与旧模型生成的向量混用。

Neo4j 由 Compose 中的 `neo4j` 服务运行，数据持久化在 Docker volume。将 `.env` 中的 `NEO4J_PASSWORD` 改为你自己的强密码；它同时用于初始化 Neo4j 容器和后端连接。`.env` 中 `NEO4J_URI=bolt://localhost:7687` 供本机直接运行后端时使用，Compose 会覆盖为容器网络地址 `bolt://neo4j:7687`。本地开发时也应使用该密码连接 Neo4j Browser。

### 3. Docker 一键启动

~~~powershell
docker compose up -d --build
~~~

访问：

- 前端：http://127.0.0.1:5173
- API：http://127.0.0.1:8000
- Neo4j Browser：http://127.0.0.1:7474

若前端端口冲突：

~~~powershell
$env:FRONTEND_PORT = "5174"
docker compose up -d --build
~~~

### 4. 本地开发

~~~powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

$env:PYTHONPATH = "$PWD\src"
python -m alembic upgrade head
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --workers 1
~~~

另开终端启动前端：

~~~powershell
cd frontend
npm install
npm run dev
~~~

也可使用本地脚本：

~~~powershell
.\scripts\start-local.ps1
.\scripts\stop-local.ps1
~~~

---

## 测试与评测

### 自动化回归

~~~powershell
python -m pytest -q
cd frontend
npm run build
~~~

当前完整后端回归：**134 passed**；前端 TypeScript 类型检查与生产构建通过。

### 系统量化评测

~~~powershell
python scripts/evaluate_runs.py --output output/evaluation/summary.json
python scripts/evaluate_runs.py --labels evals/system/cases.json --retrieval-k 10
~~~

评测原则：

- 确定性指标直接从持久化 Run 轨迹计算；
- Claim Support 的规则结果只作为代理值；
- 语义事实支持率与报告质量必须来自人工或独立 Judge 标签；
- 建议固定模型、温度、预算和数据版本，并对非确定性案例重复运行。

详细说明见 [系统评测文档](evals/system/README.md)。

---

## 常用 API

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/v1/health | 系统与依赖健康检查 |
| POST/GET | /api/v1/sessions | 创建或查询会话 |
| POST | /api/v1/sessions/{id}/messages | 发送消息并创建 Run |
| GET | /api/v1/sessions/{id}/whiteboard | 全链路白板日志 |
| GET | /api/v1/runs/{id} | Run 状态、阶段与预算 |
| GET | /api/v1/runs/{id}/events | Durable SSE 事件流 |
| GET | /api/v1/runs/{id}/evidence | Evidence Ledger |
| GET | /api/v1/runs/{id}/report | 报告与 Contract 结果 |
| POST | /api/v1/runs/{id}/pause | 在安全阶段边界暂停并保存 Checkpoint |
| POST | /api/v1/runs/{id}/cancel | 取消任务 |
| POST | /api/v1/runs/{id}/resume | 从 Checkpoint 恢复同一 Run |
| GET/PATCH | /api/v1/memories | Curated Memory 管理 |
| GET/POST | /api/v1/skills | Skill 查看、评测、启用与回滚 |
| GET | /api/v1/evaluations/runs/{run_id} | 单 Run 评测 |
| GET | /api/v1/evaluations/summary | 聚合评测指标 |

---

## 项目结构

~~~text
.
├── backend/                         # FastAPI API 与 Run 调度
├── frontend/                        # React 研究画板、白板、Memory、Skills
├── src/deepresearch_agent/
│   ├── harness/                     # Runtime、状态机、预算、恢复、Contract
│   ├── agents/multi_agent/          # Planner、Worker、Reflection、Reporter
│   ├── context/                     # 上下文块、预算与可信边界
│   ├── memory/                      # Curated Memory、摘要与历史召回
│   ├── evolution/                   # Skill 蒸馏、评测、Promote、回滚
│   ├── evaluation/                  # Agent 与检索评测
│   ├── persistence/                 # SQLite、Repository、Artifact、Migration
│   ├── retrieval/                   # GraphRAG / Web Provider
│   ├── graph/                       # 知识图谱构建与 Community
│   └── search/                      # DeepResearch 检索工具
├── tests/                           # Harness、API、Memory、Evolution、E2E
├── evals/                           # Gold Evidence 与 Judge 标签
├── docs/                            # 设计、上下文工程与评测报告
├── skills/                          # 版本化 Skill 内容
├── scripts/                         # 启停、评测和真实链路脚本
├── data/                            # SQLite 与 Artifact 运行数据
└── docker-compose.yaml
~~~

## 设计原则

- **Verified Completion over plausible output**：通过验证才算完成；
- **Evidence first**：研究结论必须能回溯到证据；
- **Durable by default**：状态、事件和副作用默认持久化；
- **Bounded context**：每个阶段都有明确上下文和预算边界；
- **Controlled evolution**：经验可以演进，但必须经过评测和人工门禁；
- **Honest failure**：证据、预算或权限不足时明确失败，不伪造成功。

---

## Star History

<a href="https://www.star-history.com/?repos=SichengLong26%2Fdeepresearch_agent_harness&amp;type=date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=SichengLong26/deepresearch_agent_harness&amp;type=date&amp;theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=SichengLong26/deepresearch_agent_harness&amp;type=date" />
    <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=SichengLong26/deepresearch_agent_harness&amp;type=date" />
  </picture>
</a>
