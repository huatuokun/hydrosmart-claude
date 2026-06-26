---
name: vue2-underscore-prefix
description: "Vue 2 does NOT create reactive proxies for data() properties starting with _ or $. This caused Dashboard.vue to crash with \"Cannot read properties of undefined\" errors."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: b45bbb74-457c-4b56-8e60-a35eada0fbf7
---

Vue 2 的 Object.defineProperty 会跳过以 `_` 或 `$` 开头的 data() 属性，导致 `this._xxx` 返回 undefined。

**Why:** Dashboard.vue 中 `_charts`、`_scrollTimer`、`_clockTimer`、`_carouselTimer` 等属性在 data() 中声明后，Vue 2 不会为其创建响应式代理。调用 `this._charts.push()` 时报 "Cannot read properties of undefined (reading 'push')"。同样，`mounted()` 中 `this._resizeHandler = ...` 创建的运行时属性也不是响应式的。

**How to apply:**
- data() 中的属性永远不要用 `_` 或 `$` 前缀：`_charts` → `echartInstances`，`_scrollTimer` → `scrollTimer`
- mounted() 中的 handler 引用也应声明在 data() 中（如 `resizeHandler: null`），不要在 mounted 中直接 `this._resizeHandler = ...`
- `_` 前缀的 methods 不受影响（methods 不经过 Object.defineProperty 代理），但为了代码一致性建议也去掉
- 这个问题只在 Vue 2 存在，Vue 3 用 Proxy 不会有此限制
