# Session: Skills directory usage
**Session ID:** local_d92ae6fe-c630-490e-86b7-3b8ebdf390f2
**日期:** 2026-06-24 ~ 2026-06-25
**主要议题:** 新电脑MCP配置、autoApprove、中文补丁自动恢复

## 概要

帮助配置新电脑的Claude Desktop环境，解决MCP工具确认弹窗和中文补丁问题。

## 关键问题和解决

### 1. MCP autoApprove 配置
- **问题**: 新电脑上MCP工具调用每次弹确认框
- **尝试**: 修改claude_desktop_config.json添加autoApprove
- **发现**: 新电脑配置在 `Claude-3p` 目录，不是 `Claude`
- **结果**: autoApprove字段已有但仍弹窗，是Claude Desktop自身控制

### 2. 新电脑MCP配置
```
desktop-commander: @wonderwhy-er/desktop-commander@0.2.35
playwright-chrome: @playwright/mcp --browser chrome
playwright-edge: @playwright/mcp --browser msedge
```

### 3. 中文补丁自动恢复
- 中文补丁来源：`nicepkg/Claude-Chinese` GitHub仓库
- 补丁已有自动任务：登录时运行 + 每小时检查
- Claude Desktop更新后可能覆盖补丁
- 创建了开机自动修复脚本兜底

### 4. Claude Desktop更新问题
- 更新后界面变英文
- 需要重新运行中文补丁
- 补丁的自动任务（ClaudeZhCNAutoPatch-Hourly）每小时检查一次

## 新电脑配置文件位置
- `C:\Users\Administrator\AppData\Local\Claude-3p\claude_desktop_config.json`

## 交付物
- claude_desktop_config.json 配置方案
- 开机自动修复脚本
- 中文补丁自动恢复方案
