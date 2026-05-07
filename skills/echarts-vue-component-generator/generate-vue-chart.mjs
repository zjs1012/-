#!/usr/bin/env node

import fs from 'node:fs';
import path from 'node:path';

const SUPPORTED_CHART_TYPES = ['bar', 'line', 'pie', 'gauge', 'liquidFill'];

function normalizeComponentName(name) {
  const raw = String(name || 'GeneratedEchartsChart').trim();
  const replaced = raw.replace(/[^a-zA-Z0-9_]/g, '_');
  if (!replaced) return 'GeneratedEchartsChart';
  if (/^[0-9]/.test(replaced)) {
    return `Chart_${replaced}`;
  }
  return replaced;
}

function parseArgs(argv) {
  const args = {};
  for (let i = 0; i < argv.length; i += 1) {
    const current = argv[i];
    if (!current.startsWith('--')) {
      continue;
    }

    const key = current.slice(2);
    const next = argv[i + 1];
    if (!next || next.startsWith('--')) {
      args[key] = true;
      continue;
    }
    args[key] = next;
    i += 1;
  }
  return args;
}

function printHelp() {
  console.log(`用法:
  node skills/echarts-vue-component-generator/generate-vue-chart.mjs \\
    --input <input.json> \\
    --output <ChartComponent.vue>

可选参数:
  --json   直接传入 JSON 字符串（与 --input 二选一）
  --help   显示帮助

示例:
  node skills/echarts-vue-component-generator/generate-vue-chart.mjs \\
    --input skills/echarts-vue-component-generator/examples/bar.json \\
    --output src/components/SalesBarChart.vue
`);
}

function readInput(args) {
  if (args.json) {
    return JSON.parse(args.json);
  }

  if (!args.input) {
    throw new Error('缺少参数：--input 或 --json');
  }

  const raw = fs.readFileSync(args.input, 'utf8');
  return JSON.parse(raw);
}

function normalizeConfig(rawConfig) {
  const chartType = rawConfig.chartType;
  if (!SUPPORTED_CHART_TYPES.includes(chartType)) {
    throw new Error(
      `不支持的 chartType: ${chartType}。仅支持: ${SUPPORTED_CHART_TYPES.join(', ')}`
    );
  }

  return {
    chartType,
    componentName: normalizeComponentName(rawConfig.componentName),
    title: rawConfig.title || '',
    subtitle: rawConfig.subtitle || '',
    seriesName: rawConfig.seriesName || '数据',
    theme:
      typeof rawConfig.theme === 'string' && rawConfig.theme.trim()
        ? rawConfig.theme.trim()
        : null,
    width: rawConfig.width || '100%',
    height: rawConfig.height || '420px',
    unit: rawConfig.unit || '%',
    xAxisData: Array.isArray(rawConfig.xAxisData)
      ? rawConfig.xAxisData
      : ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
    seriesData: Array.isArray(rawConfig.seriesData)
      ? rawConfig.seriesData.map((n) => Number(n))
      : [120, 200, 150, 80, 70, 110, 130],
    pieData: Array.isArray(rawConfig.pieData)
      ? rawConfig.pieData
      : [
      { value: 1048, name: 'Search Engine' },
      { value: 735, name: 'Direct' },
      { value: 580, name: 'Email' },
      { value: 484, name: 'Union Ads' },
      { value: 300, name: 'Video Ads' }
    ],
    gaugeValue: Number.isFinite(Number(rawConfig.gaugeValue))
      ? Number(rawConfig.gaugeValue)
      : 50,
    gaugeName: rawConfig.gaugeName || 'SCORE',
    liquidData: Array.isArray(rawConfig.liquidData)
      ? rawConfig.liquidData.map((n) => Number(n))
      : [0.6, 0.5, 0.4, 0.3]
  };
}

function toCode(value) {
  return JSON.stringify(value, null, 2);
}

function buildTitleBlock(cfg) {
  if (!cfg.title && !cfg.subtitle) {
    return '';
  }

  return `title: {
    text: ${toCode(cfg.title)},
    subtext: ${toCode(cfg.subtitle)},
    left: 'center'
  },`;
}

function buildOptionCode(cfg) {
  const titleBlock = buildTitleBlock(cfg);
  const gaugeTooltipFormatter = `{a} {b} : {c}${cfg.unit}`;
  const gaugeDetailFormatter = `{value}${cfg.unit}`;

  switch (cfg.chartType) {
    case 'bar':
      return `{
  ${titleBlock}
  tooltip: {
    trigger: 'axis'
  },
  xAxis: {
    type: 'category',
    data: ${toCode(cfg.xAxisData)}
  },
  yAxis: {
    type: 'value'
  },
  series: [
    {
      name: ${toCode(cfg.seriesName)},
      type: 'bar',
      data: ${toCode(cfg.seriesData)}
    }
  ]
}`;

    case 'line':
      return `{
  ${titleBlock}
  tooltip: {
    trigger: 'axis'
  },
  xAxis: {
    type: 'category',
    data: ${toCode(cfg.xAxisData)}
  },
  yAxis: {
    type: 'value'
  },
  series: [
    {
      name: ${toCode(cfg.seriesName)},
      type: 'line',
      data: ${toCode(cfg.seriesData)}
    }
  ]
}`;

    case 'pie':
      return `{
  ${titleBlock}
  tooltip: {
    trigger: 'item'
  },
  legend: {
    orient: 'vertical',
    left: 'left'
  },
  series: [
    {
      name: ${toCode(cfg.seriesName)},
      type: 'pie',
      radius: '50%',
      data: ${toCode(cfg.pieData)},
      emphasis: {
        itemStyle: {
          shadowBlur: 10,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.5)'
        }
      }
    }
  ]
}`;

    case 'gauge':
      return `{
  ${titleBlock}
  tooltip: {
    formatter: ${toCode(gaugeTooltipFormatter)}
  },
  series: [
    {
      name: ${toCode(cfg.seriesName)},
      type: 'gauge',
      progress: {
        show: true
      },
      detail: {
        valueAnimation: true,
        formatter: ${toCode(gaugeDetailFormatter)}
      },
      data: [
        {
          value: ${Number(cfg.gaugeValue)},
          name: ${toCode(cfg.gaugeName)}
        }
      ]
    }
  ]
}`;

    case 'liquidFill':
      return `{
  ${titleBlock}
  tooltip: {
    show: true
  },
  series: [
    {
      name: ${toCode(cfg.seriesName)},
      type: 'liquidFill',
      data: ${toCode(cfg.liquidData)},
      radius: '50%',
      label: {
        formatter: function (param) {
          return Math.round(param.value * 100) + ${toCode(cfg.unit)};
        },
        fontSize: 32
      },
      outline: {
        show: true
      }
    }
  ]
}`;

    default:
      throw new Error(`未实现的 chartType: ${cfg.chartType}`);
  }
}

function buildVueSfc(cfg) {
  const optionCode = buildOptionCode(cfg);
  const liquidFillImport =
    cfg.chartType === 'liquidFill' ? "import 'echarts-liquidfill';\n" : '';

  return `<template>
  <div ref="chartRef" class="chart-container"></div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue';
import * as echarts from 'echarts';
${liquidFillImport}
defineOptions({
  name: ${toCode(cfg.componentName)}
});

const chartRef = ref(null);
const chartTheme = ${toCode(cfg.theme)};
let chartInstance = null;

const option = ${optionCode};

const initChart = () => {
  if (!chartRef.value) return;
  chartInstance = echarts.init(chartRef.value, chartTheme || undefined);
  chartInstance.setOption(option);
};

const resizeChart = () => {
  if (chartInstance) {
    chartInstance.resize();
  }
};

onMounted(() => {
  initChart();
  window.addEventListener('resize', resizeChart);
});

onBeforeUnmount(() => {
  window.removeEventListener('resize', resizeChart);
  if (chartInstance) {
    chartInstance.dispose();
    chartInstance = null;
  }
});
</script>

<style scoped>
.chart-container {
  width: ${cfg.width};
  height: ${cfg.height};
}
</style>
`;
}

function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help) {
    printHelp();
    return;
  }

  if (!args.output) {
    throw new Error('缺少参数：--output');
  }

  const rawConfig = readInput(args);
  const cfg = normalizeConfig(rawConfig);
  const vueContent = buildVueSfc(cfg);

  const outputPath = args.output;
  fs.mkdirSync(path.dirname(outputPath), { recursive: true });
  fs.writeFileSync(outputPath, vueContent, 'utf8');

  console.log(
    `已生成 ${cfg.chartType} 组件: ${outputPath}（componentName: ${cfg.componentName}）`
  );
}

try {
  main();
} catch (error) {
  console.error(`生成失败: ${error.message}`);
  process.exit(1);
}
