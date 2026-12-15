<template>
  <div v-if="constraintSummary" class="bg-white rounded-lg shadow-md p-8">
    <h3 class="text-xl font-bold text-gray-900 mb-6">Constraint Compliance</h3>
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <div v-if="hasConstraints">
        <canvas ref="complianceChart"></canvas>
      </div>
      <div v-if="hasConstraints">
        <canvas ref="utilizationChart"></canvas>
      </div>
      <div v-else class="col-span-2 text-center py-8 text-gray-500">
        No constraints were specified for this optimization
      </div>
    </div>
  </div>
</template>

<script setup>
import { Chart, registerables } from 'chart.js'

Chart.register(...registerables)

const props = defineProps({
  constraintSummary: Object
})

const complianceChart = ref(null)
const utilizationChart = ref(null)

const hasConstraints = computed(() => {
  const cs = props.constraintSummary
  return cs && (cs.budget_cap || cs.env_cap || cs.q_min || cs.s_min)
})

onMounted(() => {
  if (hasConstraints.value) {
    createComplianceChart()
    createUtilizationChart()
  }
})

const createComplianceChart = () => {
  const cs = props.constraintSummary
  const labels = []
  const data = []
  const colors = []

  if (cs.budget_cap) {
    labels.push('Budget')
    const compliance = (cs.budget_used / cs.budget_cap) * 100
    data.push(compliance)
    colors.push(compliance <= 100 ? 'rgba(34, 197, 94, 0.8)' : 'rgba(239, 68, 68, 0.8)')
  }

  if (cs.env_cap) {
    labels.push('Environment')
    const compliance = (cs.env_used / cs.env_cap) * 100
    data.push(compliance)
    colors.push(compliance <= 100 ? 'rgba(34, 197, 94, 0.8)' : 'rgba(239, 68, 68, 0.8)')
  }

  if (cs.q_min) {
    labels.push('Quality')
    const compliance = (cs.avg_quality / cs.q_min) * 100
    data.push(compliance)
    colors.push(compliance >= 100 ? 'rgba(34, 197, 94, 0.8)' : 'rgba(239, 68, 68, 0.8)')
  }

  if (cs.s_min) {
    labels.push('Social')
    const compliance = (cs.avg_social / cs.s_min) * 100
    data.push(compliance)
    colors.push(compliance >= 100 ? 'rgba(34, 197, 94, 0.8)' : 'rgba(239, 68, 68, 0.8)')
  }

  const ctx = complianceChart.value.getContext('2d')
  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: 'Compliance %',
        data: data,
        backgroundColor: colors,
        borderColor: colors.map(c => c.replace('0.8', '1')),
        borderWidth: 2
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: {
          display: false
        },
        title: {
          display: true,
          text: 'Constraint Compliance (%)',
          font: {
            size: 16,
            weight: 'bold'
          }
        }
      },
      scales: {
        y: {
          beginAtZero: true,
          max: 120,
          ticks: {
            callback: function(value) {
              return value + '%'
            }
          }
        }
      }
    }
  })
}

const createUtilizationChart = () => {
  const cs = props.constraintSummary
  const chartData = []

  if (cs.budget_cap) {
    chartData.push({
      label: 'Budget Used',
      value: cs.budget_used,
      max: cs.budget_cap
    })
  }

  if (cs.env_cap) {
    chartData.push({
      label: 'Env Impact',
      value: cs.env_used,
      max: cs.env_cap
    })
  }

  const ctx = utilizationChart.value.getContext('2d')
  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: chartData.map(d => d.label),
      datasets: [{
        data: chartData.map(d => d.value),
        backgroundColor: [
          'rgba(239, 68, 68, 0.8)',
          'rgba(249, 115, 22, 0.8)',
          'rgba(34, 197, 94, 0.8)',
          'rgba(59, 130, 246, 0.8)'
        ],
        borderWidth: 2
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: {
          position: 'bottom'
        },
        title: {
          display: true,
          text: 'Resource Utilization',
          font: {
            size: 16,
            weight: 'bold'
          }
        },
        tooltip: {
          callbacks: {
            label: function(context) {
              const item = chartData[context.dataIndex]
              const percentage = ((item.value / item.max) * 100).toFixed(1)
              return `${context.label}: ${context.parsed.toFixed(2)} / ${item.max} (${percentage}%)`
            }
          }
        }
      }
    }
  })
}
</script>
