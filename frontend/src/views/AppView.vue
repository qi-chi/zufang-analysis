<template>
  <div class="container">
    <!-- 唯一标题区域 -->
    <header class="header">
      <h1 class="title">58同城租房数据聚类分析与推荐</h1>
      <p class="desc">
        温馨找房小助手：<br>
        ①根据预算、面积和区位筛选房源，并用聚类结果做类型标签 ②右侧展示区域平均租金的“热度”和当前房源分类一览饼图。
      </p>
      <div class="auth-status" style="margin-top: 12px; text-align: center;">
        <span v-if="!isLoggedIn" style="color: #b45309;">⚠️ 请先登录后使用智能推荐功能</span>
        <span v-if="isLoggedIn" style="color: #10ac84;">✅ 已登录，可使用智能推荐</span>
      </div>
      <!-- 临时错误提示 -->
      <div v-if="errorMsg" class="error-tip" style="color: red; text-align: center; margin: 8px 0;">
        {{ errorMsg }}
      </div>
    </header>

    <section class="services-section">
      <h2 class="services-title">我们的特色服务</h2>
      <div class="services-grid">
        <div class="service-card">
          <div class="service-icon">📊</div>
          <h3 class="service-name">智能数据分析</h3>
          <p class="service-desc">基于大数据分析，为您提供真实可靠的租房市场信息，帮助您做出明智的决策。</p>
        </div>
        <div class="service-card">
          <div class="service-icon">🎯</div>
          <h3 class="service-name">个性化推荐</h3>
          <p class="service-desc">根据您的需求和偏好，智能匹配最适合您的房源，节省您的时间和精力。</p>
        </div>
        <div class="service-card">
          <div class="service-icon">🛡️</div>
          <h3 class="service-name">安全保障</h3>
          <p class="service-desc">所有房源信息经过严格审核，确保真实可靠，为您提供安全的租房环境。</p>
        </div>
      </div>
    </section>

    <div v-if="error" class="panel">
      <b>数据加载失败：</b>
      <span class="muted">{{ error }}</span>
      <div class="muted" style="margin-top: 8px">
        请确认已将 <code>zufang_data_clustered.csv</code> 放在 <code>frontend/public/data/</code> 目录下。
      </div>
    </div>

    <div v-else-if="loading" class="panel muted">正在加载数据…</div>

    <template v-else>
      <div class="panel">
        <h2 class="ai-recommend-title">AI智能推荐</h2>
        <div class="field">
          <label>用一句话描述你的需求（自然语言）</label>
          <div style="display: flex; gap: 10px; align-items: center">
            <input
              class="input"
              v-model="naturalQuery"
              placeholder="例如：我是某某大学的学生，想在学校附近租房子"
            />
            <button class="button" type="button" style="width: 180px" @click="onSmartRecommend" :disabled="smartLoading || !isLoggedIn">
              {{ smartLoading ? "解析中…" : "智能解析并推荐" }}
            </button>
          </div>
          <p class="muted" style="margin-top: 4px">
            支持识别高校、商圈、地铁站等地标，自动推断身份和预算偏好，优先推荐性价比高的房源。
          </p>
          <div v-if="submitted && (submitted.identity || submitted.landmark || submitted.preferValue)" class="parse-result-hint" style="margin-top: 8px; padding: 8px 12px; background: #f0fdf4; border-radius: 6px; border-left: 3px solid #22c55e;">
            <span v-if="submitted.identity" style="margin-right: 12px;">👤 身份: <b>{{ submitted.identity }}</b></span>
            <span v-if="submitted.landmark" style="margin-right: 12px;">📍 地标: <b>{{ submitted.landmark }}</b> ({{ submitted.landmarkDistrict }})</span>
            <span v-if="submitted.preferValue">💰 已启用性价比优先模式</span>
          </div>
          <p class="muted" v-if="smartError" style="margin-top: 6px; color: #b45309">{{ smartError }}</p>
        </div>
      </div>

      <div class="panel">
        <h2 class="filter-title">条件筛选</h2>
        <FiltersBar :min-price="minPrice" :max-price="maxPrice" :districts="districts" @submit="onSubmit" />
      </div>

      <section class="content">
        <HouseList :houses="recommended" @select="selectedHouse = $event" />
        <div class="right-panel">
          <RentHeatmap :houses="houses" />
          <div class="card" style="margin-top: 14px; min-height: 400px">
            <h2>当前房源分类一览</h2>
            <p class="muted" v-if="!categoryNames.length">暂无分类名称（请先完成聚类并生成 cluster_name）。</p>
            <div v-else ref="pieChartRef" style="width: 100%; height: 350px;"></div>
          </div>
        </div>
      </section>

      <!-- ========== 重构后的房源详情弹窗 ========== -->
      <div v-if="selectedHouse" class="modalOverlay" @click.self="selectedHouse = null">
        <div class="modalCard">
          <div class="modalHeader">
            <div class="modalTitle">房源详情</div>
            <button class="modalClose" type="button" @click="selectedHouse = null">×</button>
          </div>
          
          <!-- 核心信息区 -->
          <div class="house-core-info">
            <h3 class="house-title">{{ selectedHouse.title || "暂无标题" }}</h3>
            <div class="core-info-grid">
              <div class="info-item">
                <span class="info-label">月租</span>
                <span class="info-value price">{{ Math.round(selectedHouse.total_price) }} 元/月</span>
              </div>
              <div class="info-item">
                <span class="info-label">户型</span>
                <span class="info-value">{{ selectedHouse.size || "暂无" }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">面积</span>
                <span class="info-value">{{ selectedHouse.square.toFixed(2) }} ㎡</span>
              </div>
              <div class="info-item">
                <span class="info-label">单价</span>
                <span class="info-value">{{ Math.round(selectedHouse.unit_price) }} 元/㎡</span>
              </div>
            </div>
          </div>

          <!-- 标签区 -->
          <div class="house-tags" v-if="selectedHouse.cluster_name">
            <span class="tag">{{ selectedHouse.cluster_name }}</span>
          </div>

          <!-- 详细信息区 -->
          <div class="house-detail-info">
            <div class="detail-row">
              <span class="detail-label">地址：</span>
              <span class="detail-value">{{ selectedHouse.address || selectedHouse.district || "暂无地址" }}</span>
            </div>
            <div class="detail-row" v-if="selectedHouse.decoration">
              <span class="detail-label">装修：</span>
              <span class="detail-value">{{ selectedHouse.decoration }}</span>
            </div>
            <div class="detail-row" v-if="selectedHouse.orientation">
              <span class="detail-label">朝向：</span>
              <span class="detail-value">{{ selectedHouse.orientation }}</span>
            </div>
            <div class="detail-row" v-if="selectedHouse.payment">
              <span class="detail-label">付款方式：</span>
              <span class="detail-value">{{ selectedHouse.payment }}</span>
            </div>
            <div class="detail-row" v-if="selectedHouse.house_type">
              <span class="detail-label">租赁类型：</span>
              <span class="detail-value">{{ selectedHouse.house_type }}</span>
            </div>
            <div class="detail-row" v-if="selectedHouse.floor">
              <span class="detail-label">楼层：</span>
              <span class="detail-value">{{ selectedHouse.floor }}</span>
            </div>
            <div class="detail-row" v-if="selectedHouse.crawl_time">
              <span class="detail-label">更新时间：</span>
              <span class="detail-value">{{ formatTime(selectedHouse.crawl_time) }}</span>
            </div>
          </div>

          <!-- 价格评估区 -->
          <div class="house-evaluation" v-if="selectedHouse.price_evaluate">
            <span class="evaluate-label">价格评估：</span>
            <span class="evaluate-value">{{ selectedHouse.price_evaluate }}</span>
          </div>

          <!-- 底部操作区（预留58同城跳转） -->
          <div class="modal-footer">
  <button 
    class="btn-58-link" 
    @click="goTo58Detail" 
    :disabled="!selectedHouse?.detail_url || selectedHouse.detail_url.trim() === '' || !selectedHouse.detail_url.startsWith('http')"
  >
    查看58同城详情
  </button>
</div>
        </div>
      </div>
    </template>

    <!-- 登录弹窗 -->
    <div v-if="showLoginModal" class="modal-overlay" @click.self="closeLoginModal">
      <div class="modal-content">
        <h3 class="modal-title">用户登录</h3>
        <div class="form-item">
          <label>用户名</label>
          <input v-model="loginForm.username" placeholder="请输入用户名" />
        </div>
        <div class="form-item">
          <label>密码</label>
          <input type="password" v-model="loginForm.password" placeholder="请输入密码" />
        </div>
        <button class="modal-btn" @click="handleLogin" :disabled="loginLoading">
          {{ loginLoading ? '登录中...' : '登录' }}
        </button>
        <p class="modal-tip">
          还没有账号？
          <span class="link" @click="openRegisterModal(); closeLoginModal()">立即注册</span>
        </p>
        <button class="modal-close" @click="closeLoginModal">关闭</button>
      </div>
    </div>

    <!-- 注册弹窗 -->
    <div v-if="showRegisterModal" class="modal-overlay" @click.self="closeRegisterModal">
      <div class="modal-content">
        <h3 class="modal-title">用户注册</h3>
        <div class="form-item">
          <label>用户名</label>
          <input v-model="registerForm.username" placeholder="请输入用户名" />
        </div>
        <div class="form-item">
          <label>密码</label>
          <input type="password" v-model="registerForm.password" placeholder="请输入密码" />
        </div>
        <div class="form-item">
          <label>邮箱</label>
          <input v-model="registerForm.email" placeholder="请输入邮箱" />
        </div>
        <button class="modal-btn" @click="handleRegister" :disabled="registerLoading">
          {{ registerLoading ? '注册中...' : '注册' }}
        </button>
        <p class="modal-tip">
          已有账号？
          <span class="link" @click="openLoginModal(); closeRegisterModal()">去登录</span>
        </p>
        <button class="modal-close" @click="closeRegisterModal">关闭</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch, nextTick } from "vue";
import { useRouter } from "vue-router";
import { useUserStore } from '@/stores/user'
import FiltersBar from "../components/FiltersBar.vue";
import HouseList from "../components/HouseList.vue";
import RentHeatmap from "../components/RentHeatmap.vue";
import { loadClusteredHouses, uniqueDistricts, type House, clamp } from "../lib/data";
import { recommendByCosine, type RecommendQuery } from "../lib/recommend";
import { parseQuery } from "../lib/parseQuery";
import * as echarts from "echarts";

// 路由实例
const router = useRouter();
// 引入Pinia用户仓库
const userStore = useUserStore()

// 登录状态：直接绑定Pinia的token
const isLoggedIn = computed(() => !!userStore.token)
const token = computed(() => userStore.token)
const user = ref<any>(null);

// 登录弹窗相关
const showLoginModal = ref(false)
const loginLoading = ref(false)
const loginForm = ref({ username: '', password: '' })

const errorMsg = ref('')

// 注册弹窗相关
const showRegisterModal = ref(false)
const registerLoading = ref(false)
const registerForm = ref({ username: '', password: '', email: '' })

// 打开登录弹窗
const openLoginModal = () => {
  showLoginModal.value = true
}

// 关闭登录弹窗
const closeLoginModal = () => {
  showLoginModal.value = false
  loginForm.value = { username: '', password: '' }
}

// 打开注册弹窗
const openRegisterModal = () => {
  showRegisterModal.value = true
}

// 关闭注册弹窗
const closeRegisterModal = () => {
  showRegisterModal.value = false
  registerForm.value = { username: '', password: '', email: '' }
}

// 登录方法（带完整提示）
const handleLogin = async () => {
  if (!loginForm.value.username || !loginForm.value.password) {
    alert('请输入用户名和密码')
    return
  }
  loginLoading.value = true
  try {
    await userStore.login(loginForm.value)
    alert('登录成功！')
    closeLoginModal()
  } catch (err: any) {
    console.log("完整错误:", err);
    alert("登录失败：" + JSON.stringify(err, null, 2));
  } finally {
    loginLoading.value = false
  }
}

// 注册方法（带完整提示）
const handleRegister = async () => {
  if (!registerForm.value.username || !registerForm.value.password) {
    alert('请输入用户名和密码（密码至少6位）')
    return
  }
  registerLoading.value = true
  try {
    await userStore.register(registerForm.value)
    alert('注册成功！请登录')
    closeRegisterModal()
    openLoginModal()
  } // 注册 catch 里改成：
  catch (err: any) {
    console.log("完整错误:", err);
    // 暴力转成字符串弹出来
    // alert("注册失败：" + JSON.stringify(err, null, 2));
    alert(err.message) // 现在会显示「用户名已存在」「用户名长度必须在3-16位之间」等
  } finally {
    registerLoading.value = false
  }
}
// 退出登录
const logout = () => {
  userStore.logout()
  alert('退出成功！')
  // 重置状态
  nextTick(() => {
    isLoggedIn.value
  })
}

const loading = ref(true);
const error = ref<string | null>(null);
const houses = ref<House[]>([]);

const naturalQuery = ref("");

const districts = computed(() => uniqueDistricts(houses.value));
const minPrice = computed(() => Math.floor(Math.min(...houses.value.map((h) => h.total_price), 0)));
const maxPrice = computed(() => Math.ceil(Math.max(...houses.value.map((h) => h.total_price), 0)));

const categoryNames = computed(() => {
  const s = new Set<string>();
  for (const h of houses.value) {
    if (h.cluster_name) s.add(h.cluster_name);
  }
  return Array.from(s).sort((a, b) => a.localeCompare(b, "zh-CN"));
});

const submitted = ref<RecommendQuery | null>(null);
const selectedHouse = ref<House | null>(null);
const pieChartRef = ref<HTMLElement | null>(null);
let pieChart: echarts.ECharts | null = null;

const recommended = computed(() => {
  if (!submitted.value) return [];
  return recommendByCosine(houses.value, submitted.value);
});

// ========== 新增：时间格式化方法 ==========
const formatTime = (time?: string | number) => {
  if (!time) return '暂无';
  return new Date(time).toLocaleString('zh-CN');
}

// ========== 新增：58同城跳转方法 ==========
const goTo58Detail = () => {
  // 调试日志：查看当前拿到的链接
  console.log("当前房源 detail_url:", selectedHouse.value?.detail_url);
  
  // 严格判断链接合法性
  if (selectedHouse.value?.detail_url && selectedHouse.value.detail_url.trim() !== "" && selectedHouse.value.detail_url.startsWith('http')) {
    window.open(selectedHouse.value.detail_url, '_blank');
  } else {
    alert('暂无有效的58同城详情链接');
  }
}

function applyQuery(q: { 
  priceMin: number; 
  priceMax: number; 
  areaMin: number; 
  district: string; 
  districts?: string[];
  preferValue?: boolean;
  identity?: string;
  landmark?: string;
  landmarkDistrict?: string;
}) {
  const lo = clamp(q.priceMin, minPrice.value, maxPrice.value);
  const hi = clamp(q.priceMax, minPrice.value, maxPrice.value);
  submitted.value = {
    priceMin: lo,
    priceMax: hi,
    areaMin: Math.max(0, q.areaMin),
    district: q.district,
    districts: q.districts,
    limit: 30,
    preferValue: q.preferValue,
    identity: q.identity,
    landmark: q.landmark,
    landmarkDistrict: q.landmarkDistrict,
  };
}

function onSubmit(p: { priceMin: number; priceMax: number; areaMin: number; district: string }) {
  applyQuery({ ...p, districts: undefined });
}

function onSmartRecommend() {
  smartParseAndRecommend();
}

const smartLoading = ref(false);
const smartError = ref<string | null>(null);

async function smartParseAndRecommend() {
  smartError.value = null;
  const text = naturalQuery.value.trim();
  if (!text) return;

  // 未登录打开弹窗
  if (!isLoggedIn.value || !token.value) {
    openLoginModal();
    return;
  }

  try {
    smartLoading.value = true;
    const resp = await fetch("/api/parse", {
      method: "POST",
      headers: { 
        "Content-Type": "application/json",
        "Authorization": `Bearer ${token.value}`
      },
      body: JSON.stringify({
        text,
        min_price: minPrice.value,
        max_price: maxPrice.value,
        districts: districts.value,
      }),
    });
    
    if (resp.status === 401) {
      smartError.value = "登录已过期，请重新登录";
      userStore.logout()
      openLoginModal()
      return;
    }

    if (!resp.ok) {
      throw new Error(await resp.text());
    }
    
    const obj = await resp.json();
    applyQuery({
      priceMin: Number(obj.priceMin),
      priceMax: Number(obj.priceMax),
      areaMin: Number(obj.areaMin),
      district: String(obj.district),
      districts: Array.isArray(obj.districts) ? obj.districts : undefined,
      preferValue: Boolean(obj.preferValue),
      identity: obj.identity || undefined,
      landmark: obj.landmark || undefined,
      landmarkDistrict: obj.landmarkDistrict || undefined,
    });
    return;
  } catch (e: any) {
    smartError.value = "大模型解析失败，已使用本地规则解析兜底。";
  } finally {
    smartLoading.value = false;
  }

  const q = parseQuery(text, { minPrice: minPrice.value, maxPrice: maxPrice.value });
  applyQuery(q);
}

onMounted(async () => {
  try {
    loading.value = true;
    houses.value = await loadClusteredHouses();
    const p15 = percentile(houses.value.map((h) => h.total_price), 0.15);
    const p75 = percentile(houses.value.map((h) => h.total_price), 0.75);
    submitted.value = {
      priceMin: Math.round(p15),
      priceMax: Math.round(p75),
      areaMin: 0,
      district: "全部",
      limit: 30,
    };
    
    nextTick(() => {
      initPieChart();
    });
  } catch (e: any) {
    error.value = e?.message ?? String(e);
  } finally {
    loading.value = false;
  }
});

function percentile(arr: number[], q: number): number {
  const a = arr.filter((x) => Number.isFinite(x)).slice().sort((x, y) => x - y);
  if (!a.length) return 0;
  const pos = (a.length - 1) * q;
  const base = Math.floor(pos);
  const rest = pos - base;
  if (a[base + 1] === undefined) return a[base]!;
  return a[base]! + rest * (a[base + 1]! - a[base]!);
}

function getCategoryColor(index: number): string {
  const colors = [
    '#FF4757', '#2ED573', '#1E90FF', '#FFA502', '#9B59B6',
    '#FF6348', '#3742FA', '#1DD1A1', '#F368E0', '#FF9FF3',
    '#54A0FF', '#5F27CD', '#00D2D3', '#FF6B6B', '#10AC84'
  ];
  return colors[index % colors.length];
}

function getCategoryCount(category: string): number {
  return houses.value.filter(h => h.cluster_name === category).length;
}

function initPieChart() {
  if (!pieChartRef.value) return;
  
  pieChart = echarts.init(pieChartRef.value);
  updatePieChart();
}

function updatePieChart() {
  if (!pieChart) return;
  
  const data = categoryNames.value.map((name, index) => ({
    value: getCategoryCount(name),
    name: name,
    itemStyle: {
      color: getCategoryColor(index)
    }
  }));
  
  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{a} <br/>{b}: {c} ({d}%)',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#f59e0b',
      borderWidth: 1,
      textStyle: {
        color: '#1f2937'
      }
    },
    legend: {
      orient: 'horizontal',
      bottom: 10,
      left: 'center',
      data: categoryNames.value,
      textStyle: {
        color: '#4b5563',
        fontSize: 12
      },
      itemWidth: 12,
      itemHeight: 12,
      itemGap: 15
    },
    series: [
      {
        name: '房源分类',
        type: 'pie',
        radius: ['45%', '75%'],
        center: ['50%', '40%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 12,
          borderColor: '#fff',
          borderWidth: 3,
          shadowBlur: 10,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.1)'
        },
        label: {
          show: false,
          position: 'center'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: '18',
            fontWeight: 'bold',
            color: '#1f2937'
          },
          itemStyle: {
            shadowBlur: 20,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.3)'
          }
        },
        labelLine: {
          show: false
        },
        data: data
      }
    ]
  };
  
  pieChart.setOption(option);
}

window.addEventListener('resize', () => {
  pieChart?.resize();
});

watch(categoryNames, () => {
  nextTick(() => {
    updatePieChart();
  });
});
</script>

<style scoped>
/* 主容器：居中+最大宽度限制 */
.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 16px;
}

/* 标题区域样式 */
.header {
  text-align: center;
  margin-bottom: 24px;
  padding: 24px;
  background: linear-gradient(135deg, rgba(255, 248, 230, 0.9), rgba(255, 235, 205, 0.8));
  border-radius: 16px;
}
.title {
  font-size: 28px;
  font-weight: 900;
  color: #1f2937;
  margin-bottom: 12px;
}
.desc {
  font-size: 16px;
  color: #92400e;
  line-height: 1.6;
}

/* 特色服务区域 */
.services-section {
  margin-bottom: 24px;
  text-align: center;
}
.services-title {
  font-size: 22px;
  color: #1f2937;
  margin-bottom: 16px;
  font-weight: 700;
}
.services-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  max-width: 1000px;
  margin: 0 auto;
}
.service-card {
  padding: 20px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  transition: transform 0.2s ease;
}
.service-card:hover {
  transform: translateY(-5px);
}
.service-icon {
  font-size: 32px;
  margin-bottom: 12px;
}
.service-name {
  font-size: 18px;
  color: #1f2937;
  margin-bottom: 8px;
  font-weight: 600;
}
.service-desc {
  font-size: 14px;
  color: #6b7280;
  line-height: 1.5;
}

/* 核心内容布局：两栏并排 */
.content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
  margin-top: 20px;
  align-items: start;
}
.right-panel {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

/* 响应式适配：小屏幕纵向堆叠 */
@media (max-width: 768px) {
  .services-grid {
    grid-template-columns: 1fr;
  }
  .content {
    grid-template-columns: 1fr;
  }
}

/* 面板样式 */
.panel {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 16px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}
.muted {
  color: #6b7280;
  font-size: 14px;
}
.field {
  margin-bottom: 16px;
}
.field label {
  display: block;
  margin-bottom: 8px;
  font-weight: 600;
  color: #1f2937;
}
.input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 14px;
}
.button {
  padding: 10px 16px;
  border: none;
  border-radius: 8px;
  background: linear-gradient(135deg, #f59e0b, #fb7185);
  color: #fff;
  font-weight: 600;
  cursor: pointer;
  transition: filter 0.2s ease;
}
.button:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}
.button:hover:not(:disabled) {
  filter: brightness(1.05);
}

/* 模态框基础样式 */
.modalOverlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}
.modalCard {
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  max-width: 550px;
  width: 90%;
  position: relative;
  max-height: 80vh;
  overflow-y: auto;
}
.modalHeader {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 12px;
  border-bottom: 1px solid #f3f4f6;
}
.modalTitle {
  font-size: 20px;
  font-weight: 700;
  color: #1f2937;
  margin: 0;
}
.modalClose {
  background: transparent;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #6b7280;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: background-color 0.2s;
}
.modalClose:hover {
  color: #1f2937;
  background-color: #f3f4f6;
}

/* ========== 新增：房源详情弹窗样式 ========== */
.house-core-info {
  margin-bottom: 20px;
}
.house-title {
  font-size: 18px;
  color: #1f2937;
  margin-bottom: 16px;
  font-weight: 600;
  line-height: 1.4;
}
.core-info-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}
.info-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.info-label {
  font-size: 12px;
  color: #9ca3af;
}
.info-value {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
}
.info-value.price {
  color: #f59e0b;
  font-size: 18px;
}

/* 标签样式 */
.house-tags {
  margin-bottom: 20px;
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
.tag {
  padding: 6px 14px;
  background: #fef3c7;
  color: #92400e;
  border-radius: 12px;
  font-size: 13px;
  font-weight: 500;
}

/* 详细信息样式 */
.house-detail-info {
  margin-bottom: 24px;
}
.detail-row {
  display: flex;
  margin-bottom: 12px;
  align-items: flex-start;
}
.detail-label {
  width: 80px;
  font-size: 14px;
  color: #6b7280;
  flex-shrink: 0;
}
.detail-value {
  font-size: 14px;
  color: #1f2937;
  flex: 1;
  word-break: break-all;
}

/* 价格评估样式 */
.house-evaluation {
  margin-bottom: 24px;
  padding: 12px 16px;
  background-color: #f0fdf4;
  border-radius: 8px;
  border-left: 3px solid #10ac84;
}
.evaluate-label {
  font-size: 14px;
  color: #6b7280;
}
.evaluate-value {
  font-size: 14px;
  color: #10ac84;
  font-weight: 600;
  margin-left: 8px;
}

/* 底部操作区 */
.modal-footer {
  text-align: center;
  padding-top: 16px;
  border-top: 1px solid #f3f4f6;
}
.btn-58-link {
  background: linear-gradient(135deg, #f59e0b, #fb7185);
  color: white;
  border: none;
  border-radius: 8px;
  padding: 10px 24px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: filter 0.2s;
}
.btn-58-link:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}
.btn-58-link:hover:not(:disabled) {
  filter: brightness(1.05);
}

/* 登录/注册弹窗样式 */
.modal-overlay {
  position: fixed;
  top: 0; left: 0; right: 0; bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
}
.modal-content {
  background: white;
  padding: 24px;
  border-radius: 16px;
  min-width: 320px;
  max-width: 400px;
}
.modal-title {
  text-align: center;
  font-size: 20px;
  font-weight: 700;
  color: #b45309;
  margin-bottom: 20px;
}
.form-item {
  margin-bottom: 16px;
}
.form-item label {
  display: block;
  font-size: 14px;
  color: #6b7280;
  margin-bottom: 8px;
}
.form-item input {
  width: 100%;
  height: 40px;
  border-radius: 8px;
  border: 1px solid #d1d5db;
  padding: 0 12px;
  font-size: 14px;
}
.modal-btn {
  width: 100%;
  height: 40px;
  border-radius: 8px;
  border: none;
  background: linear-gradient(135deg, #f59e0b, #fb7185);
  color: white;
  font-weight: 600;
  cursor: pointer;
  margin-bottom: 12px;
}
.modal-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}
.modal-tip {
  text-align: center;
  font-size: 14px;
  color: #6b7280;
  margin-bottom: 8px;
}
.link {
  color: #3b82f6;
  cursor: pointer;
  text-decoration: underline;
}
.modal-close {
  width: 100%;
  height: 36px;
  border-radius: 8px;
  border: 1px solid #d1d5db;
  background: white;
  color: #6b7280;
  cursor: pointer;
}
</style>