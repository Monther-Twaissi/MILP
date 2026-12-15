<template>
  <div class="space-y-8">
    <div v-if="constraintSummary" class="bg-white rounded-lg shadow-md p-8">
      <h2 class="text-2xl font-bold text-gray-900 mb-6">Constraint Summary</h2>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div v-if="constraintSummary.budget_cap">
          <div class="text-sm font-medium text-gray-500 mb-1">Budget</div>
          <div class="text-lg text-gray-900">
            {{ formatNumber(constraintSummary.budget_used) }} / {{ formatNumber(constraintSummary.budget_cap) }}
            <span :class="constraintSummary.budget_used <= constraintSummary.budget_cap ? 'text-green-600' : 'text-red-600'" class="text-sm ml-2">
              {{ constraintSummary.budget_used <= constraintSummary.budget_cap ? '✓' : '✗' }}
            </span>
          </div>
        </div>
        
        <div v-if="constraintSummary.env_cap">
          <div class="text-sm font-medium text-gray-500 mb-1">Environmental Impact</div>
          <div class="text-lg text-gray-900">
            {{ formatNumber(constraintSummary.env_used) }} / {{ formatNumber(constraintSummary.env_cap) }}
            <span :class="constraintSummary.env_used <= constraintSummary.env_cap ? 'text-green-600' : 'text-red-600'" class="text-sm ml-2">
              {{ constraintSummary.env_used <= constraintSummary.env_cap ? '✓' : '✗' }}
            </span>
          </div>
        </div>
        
        <div v-if="constraintSummary.q_min">
          <div class="text-sm font-medium text-gray-500 mb-1">Average Quality</div>
          <div class="text-lg text-gray-900">
            {{ formatNumber(constraintSummary.avg_quality) }} / {{ formatNumber(constraintSummary.q_min) }} (min)
            <span :class="constraintSummary.avg_quality >= constraintSummary.q_min ? 'text-green-600' : 'text-red-600'" class="text-sm ml-2">
              {{ constraintSummary.avg_quality >= constraintSummary.q_min ? '✓' : '✗' }}
            </span>
          </div>
        </div>
        
        <div v-if="constraintSummary.s_min">
          <div class="text-sm font-medium text-gray-500 mb-1">Average Social</div>
          <div class="text-lg text-gray-900">
            {{ formatNumber(constraintSummary.avg_social) }} / {{ formatNumber(constraintSummary.s_min) }} (min)
            <span :class="constraintSummary.avg_social >= constraintSummary.s_min ? 'text-green-600' : 'text-red-600'" class="text-sm ml-2">
              {{ constraintSummary.avg_social >= constraintSummary.s_min ? '✓' : '✗' }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <div v-if="selectedSuppliers && selectedSuppliers.length > 0" class="bg-white rounded-lg shadow-md p-8">
      <h2 class="text-2xl font-bold text-gray-900 mb-6">Selected Suppliers</h2>
      <div class="overflow-x-auto">
        <table class="min-w-full divide-y divide-gray-200">
          <thead class="bg-gray-50">
            <tr>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Resource ID
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Supplier ID
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Selected
              </th>
            </tr>
          </thead>
          <tbody class="bg-white divide-y divide-gray-200">
            <tr v-for="(supplier, idx) in selectedSuppliers" :key="idx">
              <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                {{ supplier.resource_id }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                {{ supplier.supplier_id }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                  Yes
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="flows && flows.length > 0" class="bg-white rounded-lg shadow-md p-8">
      <h2 class="text-2xl font-bold text-gray-900 mb-6">Material Flows</h2>
      <div class="overflow-x-auto">
        <table class="min-w-full divide-y divide-gray-200">
          <thead class="bg-gray-50">
            <tr>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Project
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Resource
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Supplier
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Period
              </th>
              <th class="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                Quantity
              </th>
            </tr>
          </thead>
          <tbody class="bg-white divide-y divide-gray-200">
            <tr v-for="(flow, idx) in paginatedFlows" :key="idx">
              <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                {{ flow.project_id }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                {{ flow.resource_id }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                {{ flow.supplier_id }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                {{ flow.period_id }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900 text-right">
                {{ formatNumber(flow.quantity) }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      
      <div v-if="flows.length > itemsPerPage" class="mt-4 flex justify-between items-center">
        <button
          @click="currentPage--"
          :disabled="currentPage === 1"
          class="px-4 py-2 border border-gray-300 rounded-lg text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          Previous
        </button>
        <span class="text-sm text-gray-700">
          Page {{ currentPage }} of {{ totalPages }}
        </span>
        <button
          @click="currentPage++"
          :disabled="currentPage === totalPages"
          class="px-4 py-2 border border-gray-300 rounded-lg text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          Next
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  selectedSuppliers: Array,
  flows: Array,
  constraintSummary: Object
})

const currentPage = ref(1)
const itemsPerPage = 20

const totalPages = computed(() => {
  if (!props.flows) return 0
  return Math.ceil(props.flows.length / itemsPerPage)
})

const paginatedFlows = computed(() => {
  if (!props.flows) return []
  const start = (currentPage.value - 1) * itemsPerPage
  const end = start + itemsPerPage
  return props.flows.slice(start, end)
})

const formatNumber = (num) => {
  if (num === null || num === undefined) return 'N/A'
  return new Intl.NumberFormat('en-US', { 
    minimumFractionDigits: 2,
    maximumFractionDigits: 2 
  }).format(num)
}
</script>
