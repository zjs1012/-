---
name: echarts-vue-chart-generator
description: 根据用户自然语言需求生成可独立运行的 Vue 单文件图表组件（Apache ECharts：柱状图、饼图、折线图、水球图、仪表盘）。
---

# ECharts → Vue 图表组件生成 Skill

在响应用户需求时，生成 **单个 `.vue` 文件**，可在已有 **Vue 3 + Vite** 项目中直接使用；图表逻辑对齐 [Apache ECharts 中文示例索引](https://echarts.apache.org/examples/zh/index.html) 与官方手册（示例在线编辑器 URL 形如：`https://echarts.apache.org/examples/zh/editor.html?c=<示例 id>`）。

## 1. 依赖与用户说明（必须在生成结果里写明）

生成组件时，在文件顶部用注释列出：

```text
npm install echarts vue-echarts
# 若水球图：
npm install echarts-liquidfill
```

- **核心**：`echarts`、`vue-echarts`（Vue 3）。
- **水球图**：额外 `echarts-liquidfill`，并在脚本中 `import 'echarts-liquidfill'`（在创建 option 之前执行一次即可），使 `series.type: 'liquidFill'` 可用。
- **容器**：组件内需有可resize的块级容器高度（如 `.chart { height: 400px; width: 100%; min-height: 240px; }`），避免高度为 0。

## 2. 从用户输入中解析的字段

在生成 option 前，从用户描述中尽量明确并落实在代码或注释中：

| 维度 | 说明 |
| --- | --- |
| 图表类型 | `bar` / `pie` / `line` / `liquidFill` / `gauge` |
| 数据 | 类目名、数值、系列名；饼/环为 `{ name, value }[]` |
| 轴与方向 | 柱状图是否横向（`xAxis: value`, `yAxis: category`） |
| 标题/图例/单位 | `title`、`legend`、`axisLabel`/`detail.formatter` 中体现单位 |
| 水球 | 主百分比（0–1 或 0–100 需与 `max` 一致）、层数、形状 `shape`、颜色 |
| 仪表 | 量程 `min`/`max`、当前值、指针/刻度风格、`detail` 显示格式 |

信息不全时：**用合理占位数据与中文 TODO 注释** 标出待替换处，仍保证可运行。

## 3. 各图类型与官方配置要点（与手册一致部分）

### 3.1 柱状图 `series.type: 'bar'`

- 类目标签放 `xAxis.data`（或横向时放 `yAxis.data`），数值放 `series.data`。
- 多系列：多个 `series` 项，共享同一套 `xAxis`/`yAxis`。
- 常用：`itemStyle`、`barWidth`、`barGap`，分类轴可设 `xAxis.type: 'category'`，数值轴 `yAxis.type: 'value'`。

参考：手册 [Basic Bar](https://echarts.apache.org/handbook/en/how-to/chart-types/bar/basic-bar)（与中文站同一套 option）。

### 3.2 饼图 `series.type: 'pie'`

- **不需要** 配置直角坐标 `xAxis`/`yAxis`。
- `series.data` 为 `{ value, name }[]`；`value` 不必手算百分比，ECharts 会按总和分配角度。
- 圆环：使用 `radius: ['40%', '70%']` 等；整圆可用 `radius: '50%'` 或像素。

参考：手册 [Basic Pie](https://echarts.apache.org/handbook/en/how-to/chart-types/pie/basic-pie)。

### 3.3 折线图 `series.type: 'line'`

- 常规：`xAxis.type: 'category'`，`yAxis.type: 'value'`，`series.data` 为数值数组。
- 线样式：`lineStyle`；数据点样式：`itemStyle`；显式数据标签：`label.show`。
- 断点：数据项使用 `'-'` 表示空值。

参考：手册 [Basic Line](https://echarts.apache.org/handbook/en/how-to/chart-types/line/basic-line)。

### 3.4 水球图 `series.type: 'liquidFill'`（扩展）

- 需安装并引入 `echarts-liquidfill`。
- `data` 为液面高度数组，例如 `[0.6, 0.5, 0.4]`（0–1）；多波层数与数组长度一致。
- 常用：`color`、`radius`、`center`、`outline`、`backgroundStyle`、`label.formatter`；`shape` 可为 `'circle'`、`'rect'` 等。

详参扩展仓库说明：[ecomfe/echarts-liquidfill](https://github.com/ecomfe/echarts-liquidfill)。

### 3.5 仪表盘 `series.type: 'gauge'`

- 量程：`min` / `max`；当前值：`series.data` 一般为含 `value` 的对象或若干指针系列（以用户描述为准）。
- 显示：`detail.formatter`（如 `'{value}%'`）、`axisLine`、`progress`、`splitLine`、`axisTick`。
- 角度：`startAngle` / `endAngle` 控制开口方向与范围。

详参 option 文档：[series-gauge](https://echarts.apache.org/option.html#series-gauge)。

## 4. 单文件 Vue 组件结构（必须遵守）

- 使用 **Vue 3**、`<script setup lang="ts">` 或 `lang="ts"` 可选；若项目无 TS 可用纯 JS。
- 使用 **`vue-echarts`** 的 `<v-chart />`（或 `VChart`），`import` 路径为 `vue-echarts`。
- 使用 ECharts **按需引入** 以控制体积，仅注册本图需要的 `Chart` 与 `Component`：

  - 柱状图：`BarChart` + `GridComponent`、`TooltipComponent`、`LegendComponent`（如需）、`TitleComponent`（如需）等。
  - 饼图：`PieChart` + `TooltipComponent`、`LegendComponent` 等（无 `GridComponent` 也可仅饼+提示）。
  - 折线图：`LineChart` + `GridComponent` 等。
  - 仪表盘：`GaugeChart` + 相应组件。
  - 水球图：在 `use([...])` 注册常规渲染器与组件后，**务必** `import 'echarts-liquidfill'`；若类型报错可用 `// @ts-expect-error` 或扩展类型声明，以不阻塞可运行为准。

- `echarts.use([...])` 在模块顶层执行一次。
- `option` 使用 `ref` 或 `shallowRef` 持有；若需响应式更新，对 `option.value` 赋新对象或合并变更。
- 模板：`<v-chart class="chart" :option="option" autoresize />`。

## 5. 输出格式（对模型的硬性要求）

1. **只输出一个 `.vue` 文件全文**（除非用户明确要求多个文件），包含 `template` / `script` / `scoped style`。
2. 文件首注释：`依赖安装命令` + `适用：Vue 3`。
3. `option` 内包含 **`title`、`tooltip`**；有类目时加 **`legend`**（饼图尤宜）。
4. 中文需求 → `title.text`、`legend`、`axis` 名称等用中文或用户指定语言。
5. 在脚本末尾或单独注释块给出 **与官方示例对照**：列出 1–2 个最接近的 `editor.html?c=...` 示例 id（如 `bar-simple`、`line-simple`、`pie-simple`、`gauge-simple`、含 liquid 的 liquidFill 类示例），便于用户打开官网对照。

## 6. 示例 id 速查（中文示例站常用）

以下 id 可在官网示例检索；生成组件时用于注释对照（若某 id 变更，以站内搜索为准）：

- 柱状：`bar-simple`、背景柱等。
- 饼图：`pie-simple`。
- 折线：`line-simple`。
- 仪表盘：`gauge-simple`（或站内搜「仪表盘」）。
- 水球：站内搜「liquidFill」或「水球」对应示例 id。

## 7. 自检清单（生成完成后内部核对）

- [ ] 对应类型的 `series.type` 正确；直角坐标系图含 `xAxis`/`yAxis`（饼/仪表/水球按规范省略或改用极坐标/独立布局）。
- [ ] 水球图已声明 `echarts-liquidfill` 依赖与 `import`。
- [ ] 图表容器有明确高度，`autoresize` 已加。
- [ ] 无浏览器专属 API；可在 Vite 开发环境直接运行。

按上述规则生成的 `.vue` 文件即视为满足「通过用户输入生成可独立运行的图表组件」之交付物。
