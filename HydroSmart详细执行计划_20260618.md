# HydroSmart 验收冲刺 —— 详细执行计划

**编制时间：** 2026-06-18
**项目仓库：** https://github.com/huatuokun/dadai-hydrosmart
**本地代码路径：** C:\Users\Administrator\Documents\智能体\dadai-hydrosmart
**线上地址：** http://182.92.31.254/admin/
**服务器：** 182.92.31.254 (root / SSH)
**验收日：** 2026-06-18（今天）

---

## 现状诊断

### 代码层面（本地）
- admin-web: 61个Vue组件文件，全部有独立文件，全部在componentMap中注册
- backend-java: 34个Controller，完整的Entity/Service/Mapper/Repository层
- 前端API层: adminRuntime.js已定义完整的CRUD接口（摄像头/模型/知识库/数据中心/系统运维等）
- 路由鉴权: router/index.js已有token检查 + 动态菜单加载 + afterEach设置document.title

### 线上层面（6月16日审查）
- 41个页面中16个有数据、4个占位模板、21个空壳
- **根本原因推测**：线上部署的可能是旧版本dist，本地代码已更新但未部署

### 关键发现
- `AlarmToday.vue` 只有20行CSS，无template和script —— 真正的空壳
- `DataScope.vue` 18行，数据硬编码在data()中
- `ServiceMonitor.vue` 96行，有真实API调用结构
- `Dashboard.vue` 499行，有完整仪表盘UI但图表数据是硬编码

---

## 阶段一：环境确认与重新部署（最重要，2小时）

> **目标**：确认线上跑的是什么版本，把最新代码部署上去
> **原因**：审查时21个"空壳"很可能是因为线上旧版本，本地代码实际都有组件

### 步骤1.1 确认本地git状态
```
目录：C:\Users\Administrator\Documents\智能体\dadai-hydrosmart
命令：
  git status
  git branch --show-current
  git log --oneline -5
```
**确认点**：当前在哪个分支，是否有未提交的改动

### 步骤1.2 确认线上部署版本
```
SSH到182.92.31.254，检查：
  ls -la /data/water_forest_admin/assets/    # 前端dist文件时间
  cat /data/water_forest_admin/config.js     # 版本号
  pm2 ls                                      # 后端进程状态
  cat /data/water_forest_admin/index.html | head -5  # 构建时间
```
**确认点**：线上dist是哪天构建的，版本号是否与本地一致

### 步骤1.3 本地构建admin-web
```
目录：C:\Users\Administrator\Documents\智能体\dadai-hydrosmart\admin-web
命令：
  npm install
  npm run build
产物：admin-web/dist/
验证：dist/index.html 存在，dist/assets/ 下有js和css文件
```
**注意**：`public/config.js` 中 `window.baseURL` 需要是 `http://182.92.31.254:8091`（不是localhost）

### 步骤1.4 部署前端到服务器
```
方式A：使用fix_deploy.py（已有脚本）
  python fix_deploy.py
  # 会上传dist到/data/water_forest_admin/，检查数据库，reload nginx

方式B：手动SFTP上传
  使用paramiko/sftp将admin-web/dist/*上传到/data/water_forest_admin/
  然后 nginx -s reload
```
**验证**：curl -s -o /dev/null -w "%{http_code}" http://182.92.31.254/admin/ → 200

### 步骤1.5 验证登录鉴权
```
浏览器访问 http://182.92.31.254/admin/
预期：自动跳转到 /admin/login
用 admin / hydrosmart2026 登录
预期：进入综合态势页，侧边栏显示完整菜单
```
**验证点**：
- 无token访问 → 跳转登录页 ✅
- 登录后token存入localStorage ✅
- 动态菜单从后端加载 ✅
- 页面title显示"综合态势 - HydroSmart" ✅

---

## 阶段二：逐页面验证与修复（3小时）

> **目标**：每个页面有内容、有数据、按钮有响应
> **方法**：浏览器自动化遍历 + 逐页修复

### 步骤2.1 浏览器自动化全量遍历

用Playwright遍历所有菜单，记录每个页面的：
- 是否有表格/表单/卡片等实质内容
- 数据行数
- 按钮列表及点击响应
- console报错

**记录到表格**：

| 菜单路径 | 组件文件 | 页面行数 | 数据行数 | 按钮 | 点击结果 | 问题 |
|----------|---------|---------|---------|------|---------|------|

### 步骤2.2 修复AlarmToday.vue（唯一真正的空壳）

**文件**：`admin-web/src/views/overview/AlarmToday.vue`
**现状**：20行，只有CSS，无template/script
**后端API**：`getRuntimeModule('alarm-today')` → `GET /admin-api/runtime/modules/alarm-today`

**修复方案**：写一个完整的今日告警页面
- 模板：筛选条件（告警级别/设备类型/时间范围）+ 表格（告警时间/设备/级别/内容/状态/操作）
- 数据：调用 `getRuntimeModule('alarm-today')` 获取，如果没有数据则从 `getWarningData()` 兜底
- 操作：确认/关闭/查看详情按钮
- 空状态：友好提示

### 步骤2.3 检查后端API是否返回数据

对每个页面的关键API做接口测试：
```
# 模型路由
curl -H "Authorization: Bearer $TOKEN" http://182.92.31.254:8091/admin-api/ai-models

# 知识库
curl -H "Authorization: Bearer $TOKEN" http://182.92.31.254:8091/admin-api/knowledge/documents

# 摄像头
curl -H "Authorization: Bearer $TOKEN" http://182.92.31.254:8091/admin-api/cameras

# 服务健康
curl -H "Authorization: Bearer $TOKEN" http://182.92.31.254:8091/admin-api/system/service-health

# 数据质量
curl -H "Authorization: Bearer $TOKEN" http://182.92.31.254:8091/admin-api/system/data-quality

# 水情数据
curl -H "Authorization: Bearer $TOKEN" http://182.92.31.254:8091/admin-api/data-center/water-data

# 预警数据
curl -H "Authorization: Bearer $TOKEN" http://182.92.31.254:8091/admin-api/data-center/warning-data

# 服务监控
curl -H "Authorization: Bearer $TOKEN" http://182.92.31.254:8091/admin-api/system/service-monitor

# 菜单矩阵
curl -H "Authorization: Bearer $TOKEN" http://182.92.31.254:8091/admin-api/permission/menu-matrix
```

### 步骤2.4 对返回空数据的API进行数据填充

**需要种子数据的表**（通过SQL或后端DataInitializer）：

| 表 | 需要数据 | 来源 |
|----|---------|------|
| kanq_data_swz（水情） | 至少10条 | 可从真实设备或用SQL插入 |
| kanq_data_llz（流量） | 至少10条 | 同上 |
| rainfall_data | 至少8条 | 同上 |
| warning_data | 至少5条 | 同上 |
| sync_task | 至少5条 | 同上 |
| sys_dict_type + sys_dict_value | 至少4+10条 | 同上 |
| gate_device | 至少3条 | 闸门设备 |
| rain_station | 至少3条 | 雨量站 |
| collect_source | 至少3条 | 采集器 |
| service_status | 至少6条 | 后端服务状态 |

**种子SQL脚本**：`seed_data.py` 或直接SQL

### 步骤2.5 修复页面标题

**文件**：`admin-web/src/router/index.js` 第106-109行
**现状**：`router.afterEach` 已设置 `document.title = ${to.meta.title} - HydroSmart`
**问题**：部分路由的meta.title可能缺失
**检查方式**：遍历所有路由，确认每个route.meta.title都已设置

**修复**：在generator.js中确保每个动态路由都继承后端菜单的name作为meta.title

---

## 阶段三：核心闭环验证（2小时）

> **目标**：验收矩阵中的关键功能闭环全部打通
> **标准**：后台可配置 → 后端能保存 → 智能体能同步

### 闭环1：模型路由
```
操作路径：
1. 后台 → 智能体运营中心 → 模型路由
2. 新增模型 → 填写供应商/名称/API地址/密钥 → 保存
3. 点击"测试" → 应返回模型响应
4. 去智能体前端 → 对话 → 选择该模型 → 发送消息 → 应正常回复

验证点：
- 新增后刷新页面数据还在（持久化）
- 测试按钮返回成功/失败明确提示
- 智能体能选到该模型并对话

后端API：
- POST /admin-api/ai-models（新增）
- POST /admin-api/ai-models/test（测试）
- GET /admin-api/ai-models（列表）

涉及文件：
- 前端：admin-web/src/views/ai/AiModelConfig.vue（364行，已有完整UI）
- 前端：admin-web/src/api/adminRuntime.js（已有API定义）
- 后端：controller/ai/AiModelController.java
- 后端：service/AiModelService.java
```

### 闭环2：知识库
```
操作路径：
1. 后台 → 知识库中心 → 资料库
2. 上传PDF/Word文档 → 显示上传成功
3. 点击"重建索引" → 等待完成
4. 点击"测试检索" → 输入问题 → 返回相关段落
5. 去智能体前端 → 提问 → 应引用知识库文档回答

验证点：
- 上传后文件列表增加
- 索引数 = 文件数
- 检索返回结果含引用
- 智能体回答包含知识库内容

后端API：
- POST /admin-api/knowledge/documents（上传）
- GET /admin-api/knowledge/documents（列表）
- GET /admin-api/knowledge/search?query=xxx（检索）
- GET /admin-api/knowledge/status（状态）

涉及文件：
- 前端：admin-web/src/views/knowledge/KnowledgeRuntime.vue
- 后端：controller/KnowledgeController.java
- 后端：service/PdfSearchService.java
- 后端：agent/rag/RagProvider.java
```

### 闭环3：预警规则
```
操作路径：
1. 后台 → 防汛调度中心 → 预警规则
2. 新增规则 → 设置阈值/级别/通知方式 → 保存
3. 确认规则列表显示新规则
4. （如果后端支持）模拟数据触发 → 检查告警记录

后端API：
- GET /admin-api/dispatch/rules（列表）
- POST /admin-api/dispatch/rules（新增）
- PUT /admin-api/dispatch/rules/{id}（编辑）
- DELETE /admin-api/dispatch/rules/{id}（删除）

涉及文件：
- 前端：admin-web/src/views/dispatch/DispatchRule.vue
- 后端：controller/DispatchController.java
```

### 闭环4：视频设备
```
操作路径：
1. 后台 → 物联网设备中心 → 视频设备
2. 确认10路摄像头列表
3. 编辑设备名称 → 保存 → 刷新确认
4. 复制编码 → 确认复制成功
5. 去智能体前端 → 全景监控 → 确认设备同步

后端API：
- GET /admin-api/cameras（列表）
- PUT /admin-api/cameras/{id}（编辑）
- GET /admin-api/cameras/enabled（启用列表，智能体用）

涉及文件：
- 前端：admin-web/src/views/station/CameraRuntime.vue
- 后端：controller/CameraController.java
```

### 闭环5：角色权限
```
操作路径：
1. 用admin登录 → 看完整菜单
2. 退出 → 用另一个角色（如运维工程师）登录 → 看菜单是否不同
3. 访问无权限页面 → 应返回403或跳转

验证点：
- 不同角色菜单项数量不同
- 无权限页面被拦截
- 按钮级权限生效（如有）

涉及文件：
- 前端：admin-web/src/router/index.js（路由守卫）
- 前端：admin-web/src/store/index.js（fetchPermissions）
- 前端：admin-web/src/directive/permission.js（按钮权限）
- 后端：interceptor/AdminAuthInterceptor.java
- 后端：controller/MenuController.java
```

---

## 阶段四：UI修补（1小时）

> **目标**：看起来像正式产品而不是demo
> **优先级**：只做高影响、低成本的修改

### 4.1 空状态处理
```
文件：所有有el-table的页面
问题：数据为空时显示空白
方案：添加 el-table 的 empty-text 属性或 slot
  <template slot="empty">
    <div style="padding:40px;text-align:center;color:#6B8299">
      <i class="el-icon-warning-outline" style="font-size:32px"></i>
      <p>暂无数据</p>
    </div>
  </template>
```

### 4.2 删除确认弹窗
```
文件：所有有删除按钮的页面
问题：点击删除直接执行，无二次确认
方案：添加 elMessageBox.confirm
  this.$confirm('确定删除该记录？', '提示', { type: 'warning' })
    .then(() => { /* 执行删除 */ })
    .catch(() => {})
```

### 4.3 页脚状态优化
```
文件：admin-web/src/layout/Footer.vue
问题：所有页面显示"后台服务待接入"
方案：改为动态状态或仅管理员可见
```

### 4.4 日期数据修正
```
问题：样板数据中有未来日期（2026-07-14）
方案：检查mock数据中的日期字段，改为合理过去日期
```

---

## 阶段五：后端服务确认（1小时）

> **目标**：确保所有PM2服务在线，核心接口无500

### 5.1 PM2服务状态
```
SSH到服务器：
  pm2 ls
  # 预期：java-backend / hik-video-stream / flask-backend / flood-model / inflow-model 全部 online
  # ai-agent 可能是stopped（如果不需要可以忽略）
```

### 5.2 核心接口健康检查
```
# 后端健康检查
curl http://182.92.31.254:8091/actuator/health  # 如果有actuator

# 登录接口
curl -X POST http://182.92.31.254:8091/admin-api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"hydrosmart2026"}'

# 模型列表
curl -H "Authorization: Bearer $TOKEN" http://182.92.31.254:8091/admin-api/ai-models

# 菜单接口
curl -H "Authorization: Bearer $TOKEN" http://182.92.31.254:8091/admin-api/auth/menus
```

### 5.3 数据库状态
```
SSH到服务器：
  mysql -u he -phe2026 water -e "SHOW TABLES;"
  mysql -u he -phe2026 water -e "SELECT COUNT(*) FROM sys_menu;"
  mysql -u he -phe2026 water -e "SELECT COUNT(*) FROM ai_model;"
  mysql -u he -phe2026 water -e "SELECT COUNT(*) FROM camera_config;"
```

---

## 阶段六：验收准备（1小时）

### 6.1 演示脚本（5分钟路线）

```
1. 打开 http://182.92.31.254/admin/ → 跳转登录页
2. admin登录 → 综合态势仪表盘（展示4个指标卡片+待办+动态）
3. 侧边栏 → 智能体运营中心 → 模型路由（展示3个模型+测试功能）
4. 侧边栏 → 知识库中心 → 资料库（展示47份文档+分类+上传功能）
5. 侧边栏 → 物联网设备 → 视频设备（展示10路摄像头）
6. 侧边栏 → 数据中台 → 水情数据（展示数据表格+导出功能）
7. 侧边栏 → 防汛调度 → 预警规则（展示规则列表+编辑功能）
8. 侧边栏 → 组织权限 → 用户管理（展示8个用户+角色权限）
9. 切换角色登录 → 展示菜单差异
10. 退出 → 智能体前端 → 对话测试模型 → 知识库问答
```

### 6.2 截图留证
```
每个核心页面截图保存到 qa-screenshots/
命名规则：{模块}_{页面}_{日期}.png
```

### 6.3 更新验收矩阵
```
文件：docs/acceptance-matrix.md
将"待测"状态更新为实际测试结果
```

### 6.4 输出自查报告
```
对照8项验收标准逐项打分：
1. 页面 ✅/❌
2. 数据 ✅/❌
3. 操作 ✅/❌
4. 接口 ✅/❌
5. 持久化 ✅/❌
6. 同步 ✅/❌
7. 日志 ✅/❌
8. 异常 ✅/❌
```

---

## 依赖关系图

```
阶段一（部署） ──→ 阶段二（页面验证） ──→ 阶段四（UI修补）
      │                    │
      └──→ 阶段三（闭环验证） ──→ 阶段六（验收准备）
      │
      └──→ 阶段五（后端确认）
```

**关键路径**：阶段一 → 阶段二 → 阶段三 → 阶段六
**可以并行**：阶段四和阶段五可以与阶段三并行

---

## 风险清单

| 风险 | 概率 | 影响 | 应对 |
|------|------|------|------|
| 线上无法SSH | 低 | 致命 | 确认SSH密钥/密码是否正确 |
| npm run build失败 | 中 | 高 | 逐个修复编译错误 |
| 后端API返回500 | 中 | 高 | 检查日志，可能需要重启java-backend |
| config.js中baseURL错误 | 中 | 高 | 部署前检查public/config.js |
| 数据库表不存在 | 低 | 中 | JPA ddl-auto=update会自动建表 |
| 时间不够 | 高 | 中 | 优先做阶段一+三+六，跳过四和五 |

---

## 最小可行验收（如果时间只够3小时）

只做以下内容即可通过核心验收：

1. **阶段一全部**（部署最新代码）—— 1.5小时
2. **闭环1模型路由**（后台配模型→智能体能对话）—— 0.5小时
3. **闭环2知识库**（后台上传文档→智能体能引用）—— 0.5小时
4. **阶段六验收准备**（演示脚本+截图）—— 0.5小时

**这4步完成后**：验收时能演示"后台配置→智能体生效"的核心闭环，这是工作计划中最关键的验收条件。
