# Session: skills
**Session ID:** local_655b20c9-da9b-4245-9d4f-08072a5da8b8
**日期:** 2026-06-24 ~ 2026-06-25
**主要议题:** 前端设计Skills搜索、安装、使用流程设计

## 概要

从抖音视频中发现的前端设计skills，经过搜索、安装、验证，并设计了完整的前端UI工作流。

## 已安装的新Skills

| Skill | 来源 | 用途 |
|-------|------|------|
| `frontend-design-official` | Anthropic官方 | 前端设计方法论，排版/配色/布局 |
| `impeccable` | GitHub: pbakaus/impeccable | AI设计反模式修复，23条规则 |
| `react-bits` | 基于reactbits.dev | 110+动效React组件指南 |
| `interaction-design` | GitHub多仓库 | 动效系统、微交互、无障碍 |

## 已有的等效Skills
- `ui-ux-pro-max` — 设计系统
- `karpathy-guidelines-zh` — 代码精简
- `vercel-react-best-practices` — React最佳实践
- `vercel-web-design-guidelines` — Web设计规范
- `anthropic-frontend-design` — 大胆视觉个性

## 四步前端UI工作流

1. **定设计系统** — `ui-ux-pro-max` + `minimax-color-font-skill`
2. **写页面 + 反模式审查** — `frontend-design-official` + `impeccable`
3. **加动效** — `interaction-design` + `react-bits`
4. **精简代码** — `karpathy-guidelines-zh`

## 按场景选用

| 场景 | 推荐skill组合 |
|------|-------------|
| 仪表板/后台 | ui-ux-pro-max → frontend-design-official → impeccable → karpathy |
| 品牌官网 | ui-ux-pro-max → anthropic-frontend-design → react-bits → interaction-design |
| 数据可视化 | ui-ux-pro-max → vercel-web-design-guidelines → vercel-react-best-practices |
| 快速原型 | frontend-design-official → karpathy |

## 水电智能体UI改造计划
12个skill按顺序串行调用：设计系统→布局重写→反模式审查→微交互→代码审查→精简代码
