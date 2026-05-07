# ECharts Vue 组件生成 Skill

该 Skill 用于把用户输入 JSON 转成可独立运行的 Vue 3 图表组件（`.vue`）。

支持图表类型：

- `bar`（柱状图）
- `line`（折线图）
- `pie`（饼图）
- `gauge`（仪表盘）
- `liquidFill`（水球图，需 `echarts-liquidfill`）

## 安装依赖

```bash
npm install echarts echarts-liquidfill
```

## 快速开始

```bash
node skills/echarts-vue-component-generator/generate-vue-chart.mjs \
  --input skills/echarts-vue-component-generator/examples/bar.json \
  --output src/components/SalesBarChart.vue
```

## 输入 JSON 关键字段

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
  "seriesData": [120, 200, 150, 80, 70, 110, 130]
}
```

`chartType` 为必填，且必须是：

`bar | line | pie | gauge | liquidFill`

## 示例输入

参见 `examples/` 目录：

- `bar.json`
- `line.json`
- `pie.json`
- `gauge.json`
- `liquidFill.json`

## 设计说明

- `bar / line / pie / gauge` 参考 Apache ECharts 官方 examples 对应 simple 示例
- `liquidFill` 参考 `echarts-liquidfill` 官方 README 的基础 option
- 生成组件默认包含：
  - `onMounted` 初始化图表
  - `onBeforeUnmount` 释放实例
  - `window.resize` 自适应
