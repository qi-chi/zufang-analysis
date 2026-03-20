<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from "vue";
import * as echarts from "echarts";
import type { House } from "../lib/data";

const props = defineProps<{
  houses: House[];
  title?: string;
}>();

const el = ref<HTMLDivElement | null>(null);
let chart: echarts.ECharts | null = null;

const data = computed(() => {
  const by = new Map<string, { sum: number; n: number }>();
  for (const h of props.houses) {
    const d = h.district || "未知区域";
    const cur = by.get(d) ?? { sum: 0, n: 0 };
    cur.sum += h.total_price;
    cur.n += 1;
    by.set(d, cur);
  }
  const rows = Array.from(by.entries())
    .map(([district, v]) => ({ district, avg: v.n ? v.sum / v.n : 0 }))
    .sort((a, b) => b.avg - a.avg)
    .slice(0, 18);

  const districts = rows.map((r) => r.district).reverse();
  const values = rows.map((r) => r.avg).reverse();
  return { districts, values };
});

function render() {
  if (!el.value) return;
  if (!chart) chart = echarts.init(el.value, undefined, { renderer: "canvas" });

  const { districts, values } = data.value;
  const min = Math.min(...values, 0);
  const max = Math.max(...values, 0);

  chart.setOption({
    title: {
      text: props.title ?? "区域租金热力图（Top 区域）",
      left: 0,
      textStyle: { fontSize: 14, fontWeight: 700, color: "#1f2937" },
    },
    grid: { left: 0, right: 10, top: 42, bottom: 8, containLabel: true },
    tooltip: {
      trigger: "item",
      formatter: (p: any) => {
        const i = p?.dataIndex ?? 0;
        const d = districts[i] ?? "";
        const v = values[i] ?? 0;
        return `${d}<br/>平均租金：<b>${Math.round(v)}</b> 元/月`;
      },
    },
    xAxis: {
      type: "value",
      axisLabel: { color: "#6b7280" },
      splitLine: { lineStyle: { color: "rgba(148,163,184,.25)" } },
      min,
      max,
    },
    yAxis: {
      type: "category",
      data: districts,
      axisLabel: { color: "#374151" },
      axisTick: { show: false },
      axisLine: { show: false },
    },
    visualMap: {
      type: "continuous",
      min,
      max,
      orient: "horizontal",
      left: 0,
      bottom: 0,
      textStyle: { color: "#6b7280" },
      inRange: { color: ["#ffedd5", "#fdba74", "#fb923c", "#f59e0b", "#b45309"] },
    },
    series: [
      {
        type: "bar",
        data: values,
        itemStyle: {
          borderRadius: [10, 10, 10, 10],
          color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
            { offset: 0, color: "rgba(245,158,11,.65)" },
            { offset: 1, color: "rgba(251,113,133,.45)" },
          ]),
        },
        barWidth: 14,
      },
    ],
  });
}

onMounted(() => {
  render();
  window.addEventListener("resize", render);
});

onUnmounted(() => {
  window.removeEventListener("resize", render);
  chart?.dispose();
  chart = null;
});

watch(data, () => render());
</script>

<template>
  <div class="card">
    <h2>区域租金热力图</h2>
    <div class="muted">颜色越暖、条形越长，代表该区域平均租金越高。</div>
    <div ref="el" style="height: 560px; margin-top: 10px"></div>
  </div>
</template>

