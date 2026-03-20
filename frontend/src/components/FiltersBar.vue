<script setup lang="ts">
import { computed, ref, watch, inject } from "vue";
// 引入用户状态和弹窗控制
import { useUserStore } from '@/stores/user'

type Props = {
  minPrice: number;
  maxPrice: number;
  districts: string[];
};

const props = defineProps<Props>();

const emit = defineEmits<{
  (e: "submit", payload: { priceMin: number; priceMax: number; areaMin: number; district: string }): void;
}>();

// 初始化用户状态
const userStore = useUserStore()

// ========== 核心：注入App.vue的弹窗控制方法 ==========
// 从App.vue注入打开登录弹窗的方法
const openLoginModal = inject<() => void>('openLoginModal')

const priceMin = ref(props.minPrice);
const priceMax = ref(props.maxPrice);
const areaMin = ref(0);
const districtQuery = ref("");
const district = ref("全部");

watch(
  () => [props.minPrice, props.maxPrice],
  () => {
    priceMin.value = props.minPrice;
    priceMax.value = props.maxPrice;
  },
);

const filteredDistricts = computed(() => {
  const q = districtQuery.value.trim();
  const base = ["全部", ...props.districts];
  if (!q) return base;
  return base.filter((d) => d.includes(q));
});

// 改造submit方法：弹出登录弹窗（而非跳新页面）
function submit() {
  // 未登录时打开弹窗
  if (!userStore.token) {
    if (openLoginModal) {
      openLoginModal() // 打开和顶部登录按钮一样的弹窗
    } else {
      // 备用方案：如果注入失败，直接提示
      alert('请先登录后使用房源推荐功能哦～')
    }
    return;
  }

  // 原有逻辑保留不变
  const a = Math.min(priceMin.value, priceMax.value);
  const b = Math.max(priceMin.value, priceMax.value);
  emit("submit", { 
    priceMin: a, 
    priceMax: b, 
    areaMin: Math.max(0, areaMin.value), 
    district: district.value 
  });
}
</script>

<template>
  <div class="panel">
    <div class="filters">
      <div class="field">
        <label>预算范围（元/月）</label>
        <div class="range">
          <input
            class="input"
            type="number"
            :min="minPrice"
            :max="maxPrice"
            v-model.number="priceMin"
          />
          <input
            class="input"
            type="number"
            :min="minPrice"
            :max="maxPrice"
            v-model.number="priceMax"
          />
        </div>
      </div>

      <div class="field">
        <label>区位搜索</label>
        <input class="input" type="text" placeholder="输入关键词，如：洪山 / 汉阳" v-model="districtQuery" />
      </div>

      <div class="field">
        <label>面积下限（㎡）</label>
        <input class="input" type="number" min="0" step="1" placeholder="可选，例如：30" v-model.number="areaMin" />
      </div>

      <div class="field">
        <label>区位选择</label>
        <select class="select" v-model="district">
          <option v-for="d in filteredDistricts" :key="d" :value="d">{{ d }}</option>
        </select>
      </div>

      <button class="button" type="button" @click="submit">开始推荐</button>
    </div>
  </div>
</template>