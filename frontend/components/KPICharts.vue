<template>
  <div class="space-y-8">
    <div class="bg-white rounded-lg shadow-md p-8">
      <h3 class="text-xl font-bold text-gray-900 mb-6">Performance Overview</h3>
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div>
          <canvas ref="costEnvChart"></canvas>
        </div>
        <div>
          <canvas ref="qualitySocialChart"></canvas>
        </div>
      </div>
    </div>

    <div class="bg-white rounded-lg shadow-md p-8">
      <h3 class="text-xl font-bold text-gray-900 mb-6">Resource Distribution</h3>
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div>
          <canvas ref="supplierChart"></canvas>
        </div>
        <div>
          <canvas ref="projectChart"></canvas>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { Chart, registerables } from 'chart.js'

Chart.register(...registerables)

const props = defineProps({
  kpis: Object,
  flows: Array,
  selectedSuppliers: Array
})

const costEnvChart = ref(null)
const qualitySocialChart = ref(null)
const supplierChart = ref(null)
const projectChart = ref(null)

onMounted(() => {
  if (props.kpis) {
    createCostEnvChart()
    createQualitySocialChart()
  }
  if (props.flows) {
    createSupplierChart()
    createProjectChart()
  }
})

const createCostEnvChart = () => {
  const ctx = costEnvChart.value.getContext('2d')
  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: ['Total Cost', 'Environmental Impact'],
      datasets: [{
        label: 'Values',
        data: [props.kpis.total_cost, props.kpis.total_env],
        backgroundColor: [
          'rgba(239, 68, 68, 0.8)',
          'rgba(249, 115, 22, 0.8)'
        ],
        borderColor: [
          'rgb(239, 68, 68)',
          'rgb(249, 115, 22)'
        ],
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
          text: 'Cost & Environmental Impact',
          font: {
            size: 16,
            weight: 'bold'
          }
        }
      },
      scales: {
        y: {
          beginAtZero: true
        }
      }
    }
  })
}

const createQualitySocialChart = () => {
  const ctx = qualitySocialChart.value.getContext('2d')
  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Quality Score', 'Social Score'],
      datasets: [{
        data: [props.kpis.total_quality, props.kpis.total_social],
        backgroundColor: [
          'rgba(34, 197, 94, 0.8)',
          'rgba(59, 130, 246, 0.8)'
        ],
        borderColor: [
          'rgb(34, 197, 94)',
          'rgb(59, 130, 246)'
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
          text: 'Quality & Social Scores',
          font: {
            size: 16,
            weight: 'bold'
          }
        }
      }
    }
  })
}

const createSupplierChart = () => {
  const supplierData = {}
  props.flows.forEach(flow => {
    if (!supplierData[flow.supplier_id]) {
      supplierData[flow.supplier_id] = 0
    }
    supplierData[flow.supplier_id] += flow.quantity
  })

  const ctx = supplierChart.value.getContext('2d')
  new Chart(ctx, {
    type: 'pie',
    data: {
      labels: Object.keys(supplierData),
      datasets: [{
        data: Object.values(supplierData),
        backgroundColor: [
          'rgba(239, 68, 68, 0.8)',
          'rgba(249, 115, 22, 0.8)',
          'rgba(34, 197, 94, 0.8)',
          'rgba(59, 130, 246, 0.8)',
          'rgba(168, 85, 247, 0.8)',
          'rgba(236, 72, 153, 0.8)'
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
          text: 'Supply by Supplier',
          font: {
            size: 16,
            weight: 'bold'
          }
        }
      }
    }
  })
}

const createProjectChart = () => {
  const projectData = {}
  props.flows.forEach(flow => {
    if (!projectData[flow.project_id]) {
      projectData[flow.project_id] = 0
    }
    projectData[flow.project_id] += flow.quantity
  })

  const ctx = projectChart.value.getContext('2d')
  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: Object.keys(projectData),
      datasets: [{
        label: 'Total Quantity',
        data: Object.values(projectData),
        backgroundColor: 'rgba(59, 130, 246, 0.8)',
        borderColor: 'rgb(59, 130, 246)',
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
          text: 'Demand by Project',
          font: {
            size: 16,
            weight: 'bold'
          }
        }
      },
      scales: {
        y: {
          beginAtZero: true
        }
      }
    }
  })
}
</script>
