---
name: strict-hydrosmart-workflow
description: 每次接任务必须严格按agent-workflow-hydrosmart流程顺序执行，不能跳过任何步骤
metadata: 
  node_type: memory
  type: feedback
  originSessionId: e94c1bb1-efdb-4575-ad9b-f7c4a3e72cf2
---

每次接任务必须严格按以下顺序执行，不能跳过、不能事后补：

1. 读 _agent_hub/START_HERE.md
2. 调用 agent-workflow-hydrosmart（加载工作流规范）
3. 调用 using-superpowers（任务分类+技能选择）
4. 调用 find-skills（搜索匹配技能）
5. 用开始任务模板正式声明（技能/分级/完成标准/执行计划）
6. 调用 writing-plans（出正式计划）
7. 按 executing-plans 逐步执行
8. 长时间任务定期给进度更新
9. 用 verification-before-completion 做验证
10. 按最终回复模板输出（已完成/验证证据/回滚点/影响范围/文档同步/技能清单）
11. 更新 _agent_hub 相关文件

**Why:** 用户明确要求严格执行。之前两次跳过步骤被用户提醒才补上，流程意识不够。
**How to apply:** 每次新对话、新任务都从第1步开始。不因为"看起来简单"就跳过。小任务也走完整流程，只是L0级别处理会简短一些。
