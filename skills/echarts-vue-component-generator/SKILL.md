# Skill: ECharts Vue 图表组件生成器

## 目标

根据用户输入（JSON），自动生成一个可独立运行的 Vue 单文件组件（`.vue`），支持以下 5 类图表：

1. 柱状图（`bar`）
2. 折线图（`line`）
3. 饼图（`pie`）
4. 水球图（`liquidFill`）
5. 仪表盘（`gauge`）

## 示例来源（官方）

- Apache ECharts examples:
  - `bar-simple.ts`
  - `line-simple.ts`
  - `pie-simple.ts`
  - `gauge-simple.ts`
- `echarts-liquidfill` 官方 README 示例（`type: 'liquidFill'`）

> 以上示例已抽象为本 Skill 的默认配置模板。

## 输入协议（JSON）

```json
{
  "componentName": "SalesBarChart",
  "chartType": "bar",
  "title": "一周销量",
  "subtitle": "示例数据",
  "theme": "light",
  "width": "100%",
  "height": "420px",
  "seriesName": "销量",
  "xAxisData": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
  "seriesData": [120, 200, 150, 80, 70, 110, 130],
  "pieData": [
    { "value": 1048, "name": "搜索引擎" },
    { "value": 735, "name": "直接访问" }
  ],
  "gaugeValue": 66,
  "gaugeName": "SCORE",
  "liquidData": [0.66, 0.55, 0.4],
  "unit": "%"
}
```

## 字段规则

- 必填：
  - `chartType`: `bar | line | pie | gauge | liquidFill`
- 推荐：
  - `componentName`, `title`, `theme`, `width`, `height`
- 按图表类型生效字段：
  - `bar / line`: `xAxisData`, `seriesData`, `seriesName`
  - `pie`: `pieData`, `seriesName`
  - `gauge`: `gaugeValue`, `gaugeName`, `unit`
  - `liquidFill`: `liquidData`, `seriesName`, `unit`

## 输出规范

生成的 `.vue` 文件必须满足：

1. 使用 Vue 3 `script setup`
2. 使用 `echarts` 初始化与销毁
3. 自动处理窗口 `resize`
4. 组件自身可直接运行（只要项目安装了依赖）
5. 当 `chartType = liquidFill` 时自动引入 `echarts-liquidfill`

## 依赖要求

```bash
npm install echarts echarts-liquidfill
```

## 生成命令

```bash
node skills/echarts-vue-component-generator/generate-vue-chart.mjs \
  --input skills/echarts-vue-component-generator/examples/bar.json \
  --output src/components/SalesBarChart.vue
```

## 验收标准

- 能根据输入 JSON 生成对应类型 Vue 图表组件
- 生成文件可在 Vue 3 项目中直接渲染
- 5 种图表类型都能正常生成且 option 结构正确
