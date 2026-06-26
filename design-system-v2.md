# HydroSmart 设计系统 v2 — 全球顶尖对标版

> 达岱水电站智能运控平台 | 对标 Stripe + Grafana + Ignition SCADA + ISA-101

## 一、设计理念

**"深蓝海洋中的数据之光"**

- 背景借鉴 **Stripe** 的深海军蓝（非纯黑），体现水电站深水场景
- 数据可视化借鉴 **Grafana** 的数据优先哲学
- 状态指示借鉴 **ISA-101** 标准："灰色是常态，颜色代表需要关注"
- 表格密度借鉴 **Linear** 的信息密度控制
- 动效借鉴 **Raycast** 的200ms流畅动画

## 二、配色体系

```css
:root {
  /* 背景层级（对标 Stripe 深海军蓝 + Grafana 层级深度） */
  --bg-deep:       #0A1628;   /* 最深层 - 深海蓝黑 */
  --bg-surface:    #111D33;   /* 面板/卡片背景 */
  --bg-raised:     #192640;   /* 悬浮/选中 */
  --bg-hover:      #213050;   /* 悬停 */
  --bg-accent:     #1A3A5C;   /* 强调区域 */

  /* 主色：水青（对标 Ignition SCADA 的 Cyan） */
  --primary:       #00D4FF;   /* 水青主色 */
  --primary-dim:   #009FCC;   /* 暗调 */
  --primary-bg:    rgba(0, 212, 255, 0.10);

  /* 辅助色：深海蓝（对标 Stripe） */
  --accent:        #3B82F6;   /* 天蓝 */
  --accent-dim:    #2563EB;
  --accent-bg:     rgba(59, 130, 246, 0.10);

  /* 功能色（对标 ISA-101 色彩层级） */
  --success:       #22C55E;   /* 正常/在线 */
  --warning:       #F59E0B;   /* 预警/待处理 */
  --danger:        #EF4444;   /* 告警/离线 */
  --info:          #6366F1;   /* 信息提示 */

  /* 文字（对标 Vercel 极简文字体系） */
  --text-1:        #F0F2F5;   /* 主文字 - 接近白但不刺眼 */
  --text-2:        #94A3B8;   /* 次文字 */
  --text-3:        #64748B;   /* 辅助/占位符 */

  /* 边框（对标 Linear 超低透明度） */
  --border:        rgba(255, 255, 255, 0.06);
  --border-light:  rgba(255, 255, 255, 0.10);

  /* 阴影（暗色主题用色调提升代替阴影） */
  --shadow-sm:     0 1px 3px rgba(0,0,0,0.5);
  --shadow-md:     0 4px 12px rgba(0,0,0,0.6);
  --shadow-lg:     0 8px 24px rgba(0,0,0,0.7);

  /* 圆角（对标 Linear 6-8px） */
  --radius-sm:     6px;
  --radius-md:     8px;
  --radius-lg:     12px;

  /* 间距（8px网格系统） */
  --gap-xs:        4px;
  --gap-sm:        8px;
  --gap-md:        16px;
  --gap-lg:        24px;
  --gap-xl:        32px;

  /* 数据可视化（对标 Grafana） */
  --chart-1:       #20C997;   /* 绿 */
  --chart-2:       #00D4FF;   /* 青 */
  --chart-3:       #3B82F6;   /* 蓝 */
  --chart-4:       #F59E0B;   /* 橙 */
  --chart-5:       #EF4444;   /* 红 */
  --chart-6:       #6366F1;   /* 紫 */
}
```

## 三、排版系统

```
H1: 22px / 700 / --text-1 / 跟踪 -0.5px
H2: 17px / 600 / --text-1 / 跟踪 -0.3px
H3: 15px / 500 / --text-1
正文: 14px / 400 / --text-1 / 行高 1.6
辅助: 12px / 400 / --text-2
数字: 14px / 500 / 等宽字体 / --text-1
```

## 四、组件规范

### 表格
- 表头：`--bg-raised`，文字 `--text-2` 13px，大写
- 行高：48px（比当前更宽松）
- 斑马纹：无（用悬停高亮代替，Linear风格）
- 悬停：`--bg-hover`
- 选中行：左边框 `--primary` 3px
- 空状态：图标 + 一句话说明

### 按钮
- Primary：`--primary` 背景，`--bg-deep` 文字，悬停亮度+10%
- Secondary：`--bg-raised` 背景，`--border-light` 边框，`--text-1` 文字
- Danger：`--danger` 背景
- Ghost：透明背景，`--text-2` 文字
- 尺寸：sm(32px) / md(36px) / lg(40px)

### 卡片
- 背景：`--bg-surface`
- 边框：1px `--border`
- 圆角：`--radius-md`
- 内边距：`--gap-lg`
- 标题：H3 样式 + 右侧操作区

### 输入框
- 背景：`--bg-deep`
- 边框：`--border`
- 聚焦：`--primary` 边框 + `--primary-bg` 外发光
- 占位符：`--text-3`

### 侧边栏
- 背景：比主背景浅一级 `--bg-surface`
- 选中项：`--primary-bg` 背景 + `--primary` 左边框
- 悬停：`--bg-hover`
- 宽度：240px（可折叠至64px图标模式）

### 状态指示
- 在线/正常：`--success` + 圆点动画
- 离线/异常：`--danger` + 闪烁动画
- 预警：`--warning` + 脉冲动画
- 数据加载：骨架屏（Shimmer效果）
```

## 五、动效规范

```
- 页面切换：淡入 200ms ease-out
- 按钮悬停：背景变化 150ms ease
- 模态框弹出：缩放+淡入 250ms ease-out
- 数字变化：Counter动画 800ms
- 表格加载：骨架屏 Shimmer 1.5s 循环
- 通知弹出：从右滑入 300ms
- 侧边栏展开：宽度变化 200ms ease
```

## 六、对标差距分析

| 维度 | 当前状态 | 目标（对标Stripe/Grafana） |
|------|---------|-------------------------|
| 配色 | 单一暗色 | 多层级蓝黑渐变 |
| 字体 | 系统默认 | Inter/DM Sans + 等宽数字 |
| 表格 | 基础el-table | 宽松行高+悬停+状态色 |
| 动效 | 无 | 骨架屏+数字动画+过渡 |
| 数据可视化 | 无图表 | ECharts暗色主题 |
| 响应式 | 固定宽度 | 弹性布局 |
| 空状态 | 空白 | 图标+提示文案 |
```
