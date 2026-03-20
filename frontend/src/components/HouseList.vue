<script setup lang="ts">
import type { House } from "../lib/data";

const props = defineProps<{
  houses: House[];
}>();

const emit = defineEmits<{
  (e: "select", h: House): void;
}>();

function priceHint(h: House): string | null {
  const p = h.pred_price;
  if (!Number.isFinite(p as number) || !p) return null;
  const actual = h.total_price;
  const diff = actual - p;
  const ratio = diff / p;

  if (Math.abs(ratio) < 0.1) {
    return `价格评估：合理（模型建议约 ${Math.round(p)} 元/月）`;
  }
  if (ratio > 0.1) {
    return `价格评估：偏贵（当前 ${Math.round(actual)}，模型建议约 ${Math.round(p)}）`;
  }
  return `价格评估：偏低，注意甄别（当前 ${Math.round(actual)}，模型建议约 ${Math.round(p)}）`;
}
</script>

<template>
  <div class="card">
    <h2>推荐房源列表</h2>
    <div v-if="props.houses.length === 0" class="muted">
      当前条件下暂无匹配房源。可以放宽预算或选择“全部”区域。
    </div>
    <div v-else class="muted">共 {{ props.houses.length }} 套（按相似度与租金排序）</div>

    <div class="list" v-if="props.houses.length">
      <div class="house" v-for="(h, idx) in props.houses" :key="idx" @click="emit('select', h)" style="cursor: pointer">
        <div class="houseTop">
          <div class="price">{{ Math.round(h.total_price) }} 元/月</div>
          <div class="badge">{{ h.cluster_name || "房源类型" }}</div>
          <div class="muted">{{ h.district || "未知区域" }}</div>
        </div>
        <div class="meta">
          面积：<b>{{ h.square.toFixed(2) }}</b> ㎡
          &nbsp; 户型：<b>{{ h.size }}</b>
          &nbsp; 单价：<b>{{ Math.round(h.unit_price) }}</b> 元/㎡
        </div>
        <div class="meta muted" v-if="priceHint(h)">
          {{ priceHint(h) }}
        </div>
      </div>
    </div>
  </div>
</template>

