---
name: workflow-violations-feedback
description: 工作流违规反馈：必须走skills流程、先理解再动手、每步验证、分批确认、完成定义明确
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 17784931-e978-4f63-a09d-027cced631e4
---

每次新任务必须严格遵守以下规则，不再让用户提醒：

**规则1：走skills流程**
- 不跳过 agent-workflow-hydroskill 的流程步骤
- L0可以简化，L3必须完整11步
- 不确定时按L3走

**规则2：先理解再动手**
- 动手前必须读 _agent_hub/START_HERE.md、01_CURRENT_TASK.md
- 确认分工（华佗/房哥/刘哥负责的模块不同）
- 确认验收标准

**规则3：API契约先行**
- 涉及前后端联调时，第一步对比前端API定义和后端Controller路径
- 先修复不匹配再改前端

**规则4：每步验证**
- 改完1个文件→立即构建→立即看效果→再改下一个
- 不是全部做完才验证

**规则5：分批确认**
- L3以上任务分批执行，每批让用户确认再继续

**规则6：完成定义明确**
- 开始时定义完成标准，结束时逐项对照
- 全部打勾才能宣布完成

**Why:** 2026-06-24的三模块升级任务中，跳过了全部11步流程，直接派智能体改代码，导致4个页面有问题（字段映射、路由错误等）。用户多次提醒"你没有走skills流程"。

**How to apply:** 每次新对话、新任务都从读START_HERE.md开始。在任务开始时主动检查此条feedback记录。
