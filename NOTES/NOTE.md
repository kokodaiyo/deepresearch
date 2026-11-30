前端页面： http://127.0.0.1:5173
后端 API： http://127.0.0.1:8000
API 文档： http://127.0.0.1:8000/docs

你提出研究需求 → 系统创建 Run → Harness 按状态机推进任务 → 每完成关键步骤就保存 Checkpoint → 执行中受预算限制，故障时按规则恢复或重新规划 → 报告通过 Completion Contract 后才算完成。