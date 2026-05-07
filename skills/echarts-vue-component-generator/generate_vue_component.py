#!/usr/bin/env python3
"""Generate standalone Vue chart components based on ECharts examples."""

from __future__ import annotations

import argparse
import json
import re
from copy import deepcopy
from pathlib import Path
from typing import Any

SUPPORTED_CHART_TYPES = ("bar", "pie", "line", "liquidfill", "gauge")

SOURCE_REFERENCES = {
    "bar": "https://github.com/apache/echarts-examples/blob/gh-pages/public/examples/ts/bar-simple.ts",
    "pie": "https://github.com/apache/echarts-examples/blob/gh-pages/public/examples/ts/pie-simple.ts",
    "line": "https://github.com/apache/echarts-examples/blob/gh-pages/public/examples/ts/line-simple.ts",
    "gauge": "https://github.com/apache/echarts-examples/blob/gh-pages/public/examples/ts/gauge-simple.ts",
    "liquidfill": "https://github.com/ecomfe/echarts-liquidfill#examples",
}

DEFAULT_OPTIONS: dict[str, dict[str, Any]] = {
    "bar": {
        "xAxis": {"type": "category", "data": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]},
        "yAxis": {"type": "value"},
        "series": [{"type": "bar", "data": [120, 200, 150, 80, 70, 110, 130]}],
    },
    "pie": {
        "title": {"text": "Referer of a Website", "subtext": "Fake Data", "left": "center"},
        "tooltip": {"trigger": "item"},
        "legend": {"orient": "vertical", "left": "left"},
        "series": [
            {
                "name": "Access From",
                "type": "pie",
                "radius": "50%",
                "data": [
                    {"value": 1048, "name": "Search Engine"},
                    {"value": 735, "name": "Direct"},
                    {"value": 580, "name": "Email"},
                    {"value": 484, "name": "Union Ads"},
                    {"value": 300, "name": "Video Ads"},
                ],
                "emphasis": {
                    "itemStyle": {"shadowBlur": 10, "shadowOffsetX": 0, "shadowColor": "rgba(0, 0, 0, 0.5)"}
                },
            }
        ],
    },
    "line": {
        "xAxis": {"type": "category", "data": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]},
        "yAxis": {"type": "value"},
        "series": [{"type": "line", "data": [150, 230, 224, 218, 135, 147, 260]}],
    },
    "liquidfill": {
        "series": [
            {
                "type": "liquidFill",
                "name": "Completion",
                "data": [0.6, 0.5, 0.4],
                "radius": "80%",
                "outline": {"show": True, "borderDistance": 4},
                "label": {"fontSize": 24},
            }
        ]
    },
    "gauge": {
        "tooltip": {"formatter": "{a} {b} : {c}%"},
        "series": [
            {
                "name": "Pressure",
                "type": "gauge",
                "progress": {"show": True},
                "detail": {"valueAnimation": True, "formatter": "{value}"},
                "data": [{"value": 50, "name": "SCORE"}],
            }
        ],
    },
}


def to_pascal_case(raw: str) -> str:
    parts = [segment for segment in re.split(r"[^A-Za-z0-9]+", raw) if segment]
    if not parts:
        return "GeneratedChart"
    name = "".join(part[:1].upper() + part[1:] for part in parts)
    if name[0].isdigit():
        name = f"Chart{name}"
    return name


def parse_numbers(raw: str, float_allowed: bool = False) -> list[float | int]:
    values: list[float | int] = []
    for item in raw.split(","):
        stripped = item.strip()
        if not stripped:
            continue
        values.append(float(stripped) if float_allowed else int(float(stripped)))
    return values


def parse_pairs(raw: str) -> list[dict[str, Any]]:
    pairs = []
    for item in raw.split(","):
        stripped = item.strip()
        if not stripped:
            continue
        if ":" not in stripped:
            raise ValueError(f"Invalid pair: {stripped}. Expected name:value.")
        name, value = stripped.split(":", 1)
        pairs.append({"name": name.strip(), "value": float(value.strip())})
    return pairs


def read_option_override(args: argparse.Namespace) -> dict[str, Any] | None:
    if args.option_json:
        return json.loads(args.option_json)
    if args.option_file:
        return json.loads(Path(args.option_file).read_text(encoding="utf-8"))
    return None


def apply_dataset_overrides(chart_type: str, option: dict[str, Any], args: argparse.Namespace) -> None:
    if chart_type in ("bar", "line"):
        if args.categories:
            option["xAxis"]["data"] = [item.strip() for item in args.categories.split(",") if item.strip()]
        if args.values:
            option["series"][0]["data"] = parse_numbers(args.values)

    if chart_type == "pie" and args.pairs:
        option["series"][0]["data"] = parse_pairs(args.pairs)

    if chart_type == "liquidfill" and args.liquid_values:
        option["series"][0]["data"] = parse_numbers(args.liquid_values, float_allowed=True)

    if chart_type == "gauge" and args.gauge_value is not None:
        option["series"][0]["data"][0]["value"] = float(args.gauge_value)


def apply_title_override(chart_type: str, option: dict[str, Any], title: str | None) -> None:
    if not title:
        return
    if chart_type in ("bar", "line", "pie"):
        option["title"] = {"text": title, "left": "center"}
        return
    if chart_type == "gauge":
        option["series"][0]["name"] = title
        option["series"][0]["data"][0]["name"] = title.upper()
        return
    if chart_type == "liquidfill":
        option["series"][0]["name"] = title


def build_option(chart_type: str, args: argparse.Namespace) -> dict[str, Any]:
    override_option = read_option_override(args)
    if override_option is not None:
        return override_option

    option = deepcopy(DEFAULT_OPTIONS[chart_type])
    apply_dataset_overrides(chart_type, option, args)
    apply_title_override(chart_type, option, args.title)
    return option


def generate_vue_sfc(component_name: str, chart_type: str, option: dict[str, Any], height: str) -> str:
    option_js = json.dumps(option, indent=2, ensure_ascii=False)
    liquidfill_import = "import 'echarts-liquidfill';\n" if chart_type == "liquidfill" else ""
    source_ref = SOURCE_REFERENCES[chart_type]

    return f"""<template>
  <div ref="chartRef" class="chart-container"></div>
</template>

<script setup>
import {{ onBeforeUnmount, onMounted, ref, watch }} from 'vue';
import * as echarts from 'echarts';
{liquidfill_import}
const props = defineProps({{
  optionOverrides: {{
    type: Object,
    default: () => ({{}})
  }}
}});

const chartRef = ref(null);
let chartInstance = null;

// Based on official example: {source_ref}
const baseOption = {option_js};

const getMergedOption = () => ({{
  ...baseOption,
  ...props.optionOverrides
}});

const renderChart = () => {{
  if (!chartRef.value) {{
    return;
  }}

  if (!chartInstance) {{
    chartInstance = echarts.init(chartRef.value);
  }}

  chartInstance.setOption(getMergedOption(), true);
}};

const handleResize = () => {{
  if (chartInstance) {{
    chartInstance.resize();
  }}
}};

onMounted(() => {{
  renderChart();
  window.addEventListener('resize', handleResize);
}});

watch(
  () => props.optionOverrides,
  () => {{
    renderChart();
  }},
  {{ deep: true }}
);

onBeforeUnmount(() => {{
  window.removeEventListener('resize', handleResize);
  if (chartInstance) {{
    chartInstance.dispose();
    chartInstance = null;
  }}
}});
</script>

<style scoped>
.chart-container {{
  width: 100%;
  height: {height};
  min-height: 280px;
}}
</style>
"""


def prompt_with_default(message: str, default: str) -> str:
    raw = input(f"{message} [{default}]: ").strip()
    return raw or default


def interactive_fill(args: argparse.Namespace) -> argparse.Namespace:
    if args.chart:
        return args

    print("Select chart type:")
    for index, chart in enumerate(SUPPORTED_CHART_TYPES, start=1):
        print(f"  {index}. {chart}")
    selection = prompt_with_default("Type number", "1")
    chart_index = int(selection) - 1
    if chart_index < 0 or chart_index >= len(SUPPORTED_CHART_TYPES):
        raise ValueError("Invalid chart selection.")
    args.chart = SUPPORTED_CHART_TYPES[chart_index]

    if not args.component_name:
        args.component_name = prompt_with_default("Vue component name", f"{args.chart}-chart")
    if not args.output:
        args.output = prompt_with_default("Output file path", f"./{to_pascal_case(args.component_name)}.vue")
    if not args.height:
        args.height = prompt_with_default("Chart height", "360px")

    if args.chart in ("bar", "line"):
        args.categories = args.categories or prompt_with_default(
            "Categories (comma separated)", "Mon,Tue,Wed,Thu,Fri,Sat,Sun"
        )
        args.values = args.values or prompt_with_default("Values (comma separated)", "120,200,150,80,70,110,130")
    elif args.chart == "pie":
        args.pairs = args.pairs or prompt_with_default(
            "Pairs name:value (comma separated)",
            "Search Engine:1048,Direct:735,Email:580,Union Ads:484,Video Ads:300",
        )
    elif args.chart == "liquidfill":
        args.liquid_values = args.liquid_values or prompt_with_default(
            "Liquid values in [0,1] (comma separated)", "0.6,0.5,0.4"
        )
    elif args.chart == "gauge":
        gauge_raw = prompt_with_default("Gauge value [0-100]", "50")
        args.gauge_value = float(gauge_raw)

    return args


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate standalone Vue SFC for ECharts.")
    parser.add_argument("--chart", choices=SUPPORTED_CHART_TYPES)
    parser.add_argument("--component-name")
    parser.add_argument("--output")
    parser.add_argument("--height", default="360px")
    parser.add_argument("--title")
    parser.add_argument("--categories", help="Comma separated x-axis categories.")
    parser.add_argument("--values", help="Comma separated numeric values for bar/line.")
    parser.add_argument("--pairs", help="Comma separated name:value entries for pie.")
    parser.add_argument("--liquid-values", help="Comma separated decimal values [0,1] for liquid fill.")
    parser.add_argument("--gauge-value", type=float, help="Gauge value.")
    parser.add_argument("--option-json", help="Full option override as JSON string.")
    parser.add_argument("--option-file", help="Path to JSON file for full option override.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    args = interactive_fill(args)

    component_name = to_pascal_case(args.component_name or f"{args.chart}-chart")
    output_file = Path(args.output or f"./{component_name}.vue")
    output_file.parent.mkdir(parents=True, exist_ok=True)

    option = build_option(args.chart, args)
    vue_content = generate_vue_sfc(component_name, args.chart, option, args.height)
    output_file.write_text(vue_content, encoding="utf-8")

    print(f"Generated {output_file}")
    print(f"Component: {component_name}")
    print(f"Chart type: {args.chart}")


if __name__ == "__main__":
    main()
