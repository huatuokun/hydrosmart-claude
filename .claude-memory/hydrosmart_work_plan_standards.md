---
name: hydrosmart-work-plan-standards
description: 达岱水电站工作计划的验收标准，含8项功能完成标准、菜单闭环5问、数据同步标准、RAGOps标准、模型治理标准
metadata: 
  node_type: memory
  type: reference
  originSessionId: e94c1bb1-efdb-4575-ad9b-f7c4a3e72cf2
---

工作计划文档位置：用户上传的"达岱水电站智能体与后台管理系统工作计划.docx"
AGENT_WORKFLOW位置：项目目录下AGENT_WORKFLOW.md（英文）+ Skills中文版

**Why:** 用户有详细的验收标准文档，包含20个章节、5套任务清单(A-E)、8项功能完成标准、菜单闭环5问矩阵。之前检查只按"有没有内容"评估，应按工作计划标准评估。

**How to apply:** 
- 每个页面必须回答5问：管理什么？改了什么？同步到哪？怎么验证？失败了怎么办
- 功能完成标准8项：页面/数据/操作/接口/持久化/同步/日志/异常
- 数据必须区分真实/模拟/备用，不能用启用状态冒充在线状态
- 后台改动能同步到智能体是核心验收条件
- 当前按此标准完成度约25-30%
- Skills版工作流比上传的AGENT_WORKFLOW.md多了"密钥与安全"章节，应以Skills版为准
