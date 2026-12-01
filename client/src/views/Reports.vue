<template>
  <div class="reports">
    <div class="page-header">
      <h2>{{ t('reports.title') }}</h2>
      <p>{{ t('reports.description') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('reports.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else-if="isEmpty" class="card">
      <p class="empty-state">{{ t('reports.noData') }}</p>
    </div>
    <div v-else>
      <!-- Quarterly Performance -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('reports.quarterly.title') }}</h3>
        </div>
        <div class="table-container">
          <table class="reports-table">
            <thead>
              <tr>
                <th>{{ t('reports.quarterly.quarter') }}</th>
                <th>{{ t('reports.quarterly.totalOrders') }}</th>
                <th>{{ t('reports.quarterly.totalRevenue') }}</th>
                <th>{{ t('reports.quarterly.avgOrderValue') }}</th>
                <th>{{ t('reports.quarterly.fulfillmentRate') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="q in quarterlyData" :key="q.quarter">
                <td><strong>{{ q.quarter }}</strong></td>
                <td>{{ formatCount(q.total_orders) }}</td>
                <td>{{ formatMoney(q.total_revenue) }}</td>
                <td>{{ formatMoney(q.avg_order_value) }}</td>
                <td>
                  <span :class="getFulfillmentClass(q.fulfillment_rate)">
                    {{ formatPercent(q.fulfillment_rate) }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Monthly Trends Chart -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('reports.trend.title') }}</h3>
        </div>
        <div class="chart-container">
          <div class="bar-chart" role="img" :aria-label="t('reports.trend.chartLabel')">
            <div v-for="month in monthlyData" :key="month.month" class="bar-wrapper">
              <div class="bar-container">
                <div
                  class="bar"
                  :style="{ height: getBarHeight(month.revenue) + 'px' }"
                  :title="formatMoney(month.revenue)"
                  :aria-label="formatMonth(month.month) + ': ' + formatMoney(month.revenue)"
                ></div>
              </div>
              <div class="bar-label">{{ formatMonth(month.month) }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Month-over-Month Comparison -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('reports.monthly.title') }}</h3>
        </div>
        <div class="table-container">
          <table class="reports-table">
            <thead>
              <tr>
                <th>{{ t('reports.monthly.month') }}</th>
                <th>{{ t('reports.monthly.orders') }}</th>
                <th>{{ t('reports.monthly.revenue') }}</th>
                <th>{{ t('reports.monthly.change') }}</th>
                <th>{{ t('reports.monthly.growthRate') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in monthlyRows" :key="row.month">
                <td><strong>{{ formatMonth(row.month) }}</strong></td>
                <td>{{ formatCount(row.order_count) }}</td>
                <td>{{ formatMoney(row.revenue) }}</td>
                <td>
                  <span v-if="row.hasPrevious" :class="row.changeClass">{{ formatChange(row.change) }}</span>
                  <span v-else>-</span>
                </td>
                <td>
                  <span v-if="row.hasPrevious" :class="row.changeClass">{{ formatGrowth(row.growth) }}</span>
                  <span v-else>-</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Summary Stats -->
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">{{ t('reports.stats.totalRevenue') }}</div>
          <div class="stat-value">{{ formatMoney(totalRevenue) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('reports.stats.avgMonthlyRevenue') }}</div>
          <div class="stat-value">{{ formatMoney(avgMonthlyRevenue) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('reports.stats.totalOrders') }}</div>
          <div class="stat-value">{{ formatCount(totalOrders) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('reports.stats.bestQuarter') }}</div>
          <div class="stat-value">{{ bestQuarter || '-' }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted } from 'vue'
import { api } from '../api'
import { useFilters } from '../composables/useFilters'
import { useI18n } from '../composables/useI18n'
import { formatCurrency } from '../utils/currency'

// Coerce possibly-missing API values to a finite number so formatters never throw or print NaN
const toNumber = (value) => {
  const n = Number(value)
  return Number.isFinite(n) ? n : 0
}

export default {
  name: 'Reports',
  setup() {
    const { t, currentLocale, currentCurrency } = useI18n()

    const loading = ref(true)
    const error = ref(null)
    const quarterlyData = ref([])
    const monthlyData = ref([])

    const {
      selectedPeriod,
      selectedLocation,
      selectedCategory,
      selectedStatus,
      getCurrentFilters
    } = useFilters()

    // Filter changes can fire reloads faster than the API answers. Each call takes a ticket,
    // and only the latest ticket may write results or clear `loading`, so a slow older
    // response cannot overwrite newer data.
    let requestId = 0

    const loadData = async () => {
      const thisRequest = ++requestId
      loading.value = true
      error.value = null
      try {
        const filters = getCurrentFilters()
        const [quarterly, monthly] = await Promise.all([
          api.getQuarterlyReports(filters),
          api.getMonthlyTrends(filters)
        ])
        if (thisRequest !== requestId) return
        quarterlyData.value = Array.isArray(quarterly) ? quarterly : []
        monthlyData.value = Array.isArray(monthly) ? monthly : []
      } catch (err) {
        if (thisRequest !== requestId) return
        error.value = t('reports.loadError') + ': ' + err.message
        console.error('Failed to load reports:', err)
      } finally {
        if (thisRequest === requestId) loading.value = false
      }
    }

    watch([selectedPeriod, selectedLocation, selectedCategory, selectedStatus], () => {
      loadData()
    })

    onMounted(loadData)

    const isEmpty = computed(() => quarterlyData.value.length === 0 && monthlyData.value.length === 0)

    // Summary stats are derived once per data change instead of per render
    const totalRevenue = computed(() =>
      monthlyData.value.reduce((sum, m) => sum + toNumber(m.revenue), 0)
    )

    const avgMonthlyRevenue = computed(() =>
      monthlyData.value.length > 0 ? totalRevenue.value / monthlyData.value.length : 0
    )

    const totalOrders = computed(() =>
      monthlyData.value.reduce((sum, m) => sum + toNumber(m.order_count), 0)
    )

    const bestQuarter = computed(() => {
      let best = ''
      let bestRevenue = 0
      for (const q of quarterlyData.value) {
        if (toNumber(q.total_revenue) > bestRevenue) {
          bestRevenue = toNumber(q.total_revenue)
          best = q.quarter
        }
      }
      return best
    })

    // Computed once so each bar's height is O(1) instead of rescanning every month per bar
    const maxRevenue = computed(() =>
      monthlyData.value.reduce((max, m) => Math.max(max, toNumber(m.revenue)), 0)
    )

    // Pair each month with its predecessor up front; rows are keyed by month, not position
    const monthlyRows = computed(() =>
      monthlyData.value.map((m, index) => {
        const hasPrevious = index > 0
        const current = toNumber(m.revenue)
        const previous = hasPrevious ? toNumber(monthlyData.value[index - 1].revenue) : 0
        const change = current - previous
        return {
          ...m,
          hasPrevious,
          change,
          // Percent growth is undefined when the previous month had no revenue
          growth: previous === 0 ? null : (change / previous) * 100,
          changeClass: change > 0 ? 'positive-change' : change < 0 ? 'negative-change' : ''
        }
      })
    )

    const formatMoney = (amount) => formatCurrency(toNumber(amount), currentCurrency.value)

    const formatCount = (n) => toNumber(n).toLocaleString(currentLocale.value === 'ja' ? 'ja-JP' : 'en-US')

    const formatPercent = (n) => toNumber(n) + '%'

    // Explicit sign so direction is visible without relying on colour alone
    const formatChange = (change) => {
      if (change > 0) return '+' + formatMoney(change)
      if (change < 0) return '-' + formatMoney(Math.abs(change))
      return formatMoney(0)
    }

    const formatGrowth = (growth) => {
      if (growth === null || !Number.isFinite(growth)) return t('reports.notAvailable')
      return (growth > 0 ? '+' : '') + growth.toFixed(1) + '%'
    }

    // API months are 'YYYY-MM'. Validate before building a Date; fall back to the raw value.
    const formatMonth = (monthStr) => {
      if (typeof monthStr !== 'string') return '-'
      const match = /^(\d{4})-(\d{2})$/.exec(monthStr)
      if (!match) return monthStr || '-'
      const monthNum = Number(match[2])
      const date = new Date(Number(match[1]), monthNum - 1, 1)
      if (monthNum < 1 || monthNum > 12 || isNaN(date.getTime())) return monthStr
      // Same locale mapping as Orders.vue
      const locale = currentLocale.value === 'ja' ? 'ja-JP' : 'en-US'
      return date.toLocaleDateString(locale, { year: 'numeric', month: 'short' })
    }

    // Max bar height is 200px; guard max === 0 so empty/zero data never yields NaN
    const getBarHeight = (revenue) => {
      if (maxRevenue.value <= 0) return 0
      return (Math.max(toNumber(revenue), 0) / maxRevenue.value) * 200
    }

    const getFulfillmentClass = (rate) => {
      const r = toNumber(rate)
      if (r >= 90) return 'badge success'
      if (r >= 75) return 'badge warning'
      return 'badge danger'
    }

    return {
      t,
      loading,
      error,
      isEmpty,
      quarterlyData,
      monthlyData,
      monthlyRows,
      totalRevenue,
      avgMonthlyRevenue,
      totalOrders,
      bestQuarter,
      formatMoney,
      formatCount,
      formatPercent,
      formatChange,
      formatGrowth,
      formatMonth,
      getBarHeight,
      getFulfillmentClass
    }
  }
}
</script>

<style scoped>
/* .card, .card-header, .card-title, tables, .badge, .loading and .error come from the global styles in App.vue */
.chart-container {
  padding: var(--space-8) var(--space-4);
  min-height: 300px;
  /* Scrolls sideways on narrow screens rather than squeezing 12 bars together */
  overflow-x: auto;
}

.empty-state {
  padding: var(--space-8);
  text-align: center;
  color: var(--color-text-muted);
}

.bar-chart {
  display: flex;
  align-items: flex-end;
  justify-content: space-around;
  height: 250px;
  gap: var(--space-2);
}

.bar-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
  max-width: 80px;
}

.bar-container {
  height: 200px;
  display: flex;
  align-items: flex-end;
  width: 100%;
}

.bar {
  width: 100%;
  /* No token exists for the light end of the gradient (#60a5fa) */
  background: linear-gradient(to top, var(--color-accent), #60a5fa);
  border-radius: 4px 4px 0 0;
  transition: all 0.3s;
  cursor: pointer;
}

.bar:hover {
  filter: brightness(0.9);
}

.bar-label {
  font-size: var(--text-xs);
  color: var(--color-text-muted);
  text-align: center;
  transform: rotate(-45deg);
  white-space: nowrap;
  margin-top: var(--space-6);
}

.stats-grid {
  margin-top: var(--space-6);
}

/* Summary cards reuse the global .stat-card; only the accent edge is specific to this page */
.stat-card {
  border-left: 4px solid var(--color-accent);
}

.positive-change {
  color: var(--color-success);
  font-weight: 600;
}

.negative-change {
  color: var(--color-danger);
  font-weight: 600;
}

@media (max-width: 768px) {
  .bar-chart {
    min-width: 480px;
  }
}
</style>
