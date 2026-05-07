# ECharts Vue Component Generator Skill

Generate standalone Vue Single File Components (`.vue`) from user input, based on official ECharts examples for:

- Bar (`bar`)
- Pie (`pie`)
- Line (`line`)
- Liquid Fill (`liquidfill`)
- Gauge (`gauge`)

## Example Sources

- Bar: `bar-simple.ts`
- Pie: `pie-simple.ts`
- Line: `line-simple.ts`
- Gauge: `gauge-simple.ts`
- Liquid Fill: `echarts-liquidfill` official examples

See references embedded in generated component files.

## Prerequisites

In your Vue project:

```bash
npm install echarts
```

For liquid fill charts:

```bash
npm install echarts-liquidfill
```

## How to Use

### 1) Interactive mode (recommended)

```bash
python3 skills/echarts-vue-component-generator/generate_vue_component.py
```

Then provide user inputs in terminal prompts:
- chart type
- component name
- output file path
- chart height
- chart data

### 2) Command mode

Generate a bar chart component:

```bash
python3 skills/echarts-vue-component-generator/generate_vue_component.py \
  --chart bar \
  --component-name SalesBar \
  --output src/components/SalesBar.vue \
  --categories "Q1,Q2,Q3,Q4" \
  --values "120,240,180,300" \
  --title "Quarterly Sales"
```

Generate a pie chart component:

```bash
python3 skills/echarts-vue-component-generator/generate_vue_component.py \
  --chart pie \
  --component-name TrafficPie \
  --output src/components/TrafficPie.vue \
  --pairs "Search:1048,Direct:735,Email:580,Ads:484,Video:300"
```

Generate a liquid fill component:

```bash
python3 skills/echarts-vue-component-generator/generate_vue_component.py \
  --chart liquidfill \
  --component-name CompletionLiquid \
  --output src/components/CompletionLiquid.vue \
  --liquid-values "0.72,0.66,0.58"
```

## Full Option Override

If user input should directly control full chart option:

```bash
python3 skills/echarts-vue-component-generator/generate_vue_component.py \
  --chart gauge \
  --option-file ./my-gauge-option.json \
  --output src/components/CustomGauge.vue
```

Or:

```bash
python3 skills/echarts-vue-component-generator/generate_vue_component.py \
  --chart line \
  --option-json '{"xAxis":{"type":"category","data":["Mon","Tue"]},"yAxis":{"type":"value"},"series":[{"type":"line","data":[12,30]}]}' \
  --output src/components/FastLine.vue
```

## Output Features

Generated Vue components include:
- `script setup` style component code
- `echarts.init`, resize handling, cleanup on unmount
- optional `optionOverrides` prop for runtime override
- base option initialized from official examples
