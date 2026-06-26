# HydroSmart 设计系统

> 达岱水电站智能运控平台 — 视觉设计规范

## 一、设计理念

- **工业感**：SCADA风格，数据密度高，信息层次清晰
- **水主题**：蓝绿色系，呼应水电站业务场景
- **暗色友好**：长时间值班不伤眼，关键信息一目了然

## 二、配色体系（Design Tokens）

```css
:root {
  /* 背景层级 */
  --bg-deep:     #0A1020;   /* 最深层背景 */
  --bg-surface:  #131B2E;   /* 卡片/面板背景 */
  --bg-raised:   #1C2640;   /* 悬浮/选中状态 */
  --bg-hover:    #243050;   /* 悬停状态 */

  /* 主色：水青 */
  --primary:     #20C997;   /* 主色 - 水青 */
  --primary-dim: #17A882;   /* 主色暗调 */
  --primary-bg:  rgba(32, 201, 151, 0.12);  /* 主色背景 */

  /* 辅助色：天蓝 */
  --accent:      #3B82F6;   /* 辅助蓝 */
  --accent-dim:  #2563EB;
  --accent-bg:   rgba(59, 130, 246, 0.12);

  /* 功能色 */
  --success:     #10B981;   /* 成功/在线 */
  --warning:     #F59E0B;   /* 警告/待处理 */
  --danger:      #EF4444;   /* 危险/离线 */
  --info:        #6366F1;   /* 信息/提示 */

  /* 文字 */
  --text-1:      #E8ECF1;   /* 主文字 */
  --text-2:      #94A3B8;   /* 次文字 */
  --text-3:      #64748B;   /* 辅助文字 */

  /* 边框 */
  --border:      #1E293B;
  --border-light:#2D3A50;

  /* 阴影 */
  --shadow-sm:   0 1px 3px rgba(0,0,0,0.4);
  --shadow-md:   0 4px 12px rgba(0,0,0,0.5);
  --shadow-lg:   0 8px 24px rgba(0,0,0,0.6);

  /* 圆角 */
  --radius-sm:   6px;
  --radius-md:   10px;
  --radius-lg:   14px;

  /* 间距 */
  --gap-xs:      4px;
  --gap-sm:      8px;
  --gap-md:      16px;
  --gap-lg:      24px;
  --gap-xl:      32px;
}
```

## 三、排版

```
标题H1: 22px / 600 / --text-1
标题H2: 18px / 600 / --text-1
标题H3: 16px / 500 / --text-1
正文:   14px / 400 / --text-1
辅助:   12px / 400 / --text-2
```

## 四、组件规范

### 表格
- 表头：`--bg-raised`，文字 `--text-2`，字号 13px
- 行高：44px
- 斑马纹：奇数行 `--bg-surface`，偶数行 `--bg-deep`
- 悬停：`--bg-hover`
- 选中行：左边框 `--primary` 3px

### 按钮
- Primary：背景 `--primary`，文字 `--bg-deep`
- Secondary：背景 `--bg-raised`，边框 `--border-light`
- Danger：背景 `--danger`

### 卡片
- 背景：`--bg-surface`
- 边框：`--border`
- 圆角：`--radius-md`
- 阴影：`--shadow-sm`
- 内边距：`--gap-lg`

### 状态指示
- 在线/正常：`--success` + 绿色圆点
- 离线/异常：`--danger` + 红色圆点
- 待处理：`--warning` + 橙色圆点
```
