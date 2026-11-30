# deepresearch

面向复杂研究任务的证据驱动、多智能体研究应用。项目把研究过程组织为可持久化、可观测、可恢复的执行流程。

## 项目背景

复杂研究通常需要拆分问题、检索多个来源、整理证据并反复校验。普通问答流程难以管理长任务、中断恢复和来源追溯。deepresearch 以 Agent Harness 管理研究任务的状态、预算和执行记录，并组合私有知识库与 Web 检索，帮助用户从问题推进到有证据支撑的报告。

## 技术栈

| 层 | 技术 |
|---|---|
| Agent 与模型 | LangChain、LangGraph、OpenAI-compatible API |
| 后端 API | Python、FastAPI、SQLAlchemy、SQLite、Alembic |
| 检索与知识库 | Tavily、Neo4j、APOC/GDS、Faiss、SentenceTransformers |
| 前端 | React 18、TypeScript、Vite、TanStack Query |
| 部署 | Docker Compose、Nginx、Uvicorn |

## 如何运行

### 前置条件

- Docker Desktop（推荐的运行方式）
- 可用的 OpenAI 兼容模型 API
- Web 检索需要 Tavily API Key
- 本地向量嵌入示例使用 Ollama 和 BGE-M3

### 配置并启动

```bash
cp .env.example .env
```

编辑 `.env`，至少填写 `OPENAI_API_KEY` 和 `NEO4J_PASSWORD`；需要 Web 搜索时填写 `TAVILY_API_KEY`。默认嵌入服务配置面向 Docker 中的 Ollama，可先在宿主机启动 Ollama 并拉取模型：

```bash
ollama pull bge-m3
```

启动全部服务：

```bash
docker compose up -d --build
```

访问地址：

- 前端：<http://127.0.0.1:5173>
- API：<http://127.0.0.1:8000>
- Neo4j Browser：<http://127.0.0.1:7474>

查看服务日志或停止服务：

```bash
docker compose logs -f
docker compose down
```

需要调整前端端口时，在 `.env` 中修改 `FRONTEND_PORT`。更多配置项见 [.env.example](.env.example)。

## 项目亮点

- **可恢复执行：**持久化 Session、Run、事件和检查点，支持中断恢复、取消与重试。
- **多阶段研究：**将上下文构建、计划、执行、报告和验证串成闭环，并通过完成门禁检查结果。
- **证据优先：**结合私有知识库与 Web 检索，保留来源和证据上下文，便于追溯研究结论。
- **运行可控：**对时间、Token、工具调用和并发等资源设置预算，并提供运行过程可观测能力。
- **可持续改进：**提供 Memory、Skill 演进和评测机制，让经验经过评估后再用于后续任务。
