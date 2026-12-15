<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
    <div class="mb-8">
      <NuxtLink to="/" class="text-primary-600 hover:text-primary-700 font-medium">
        ← Back to Upload
      </NuxtLink>
    </div>

    <div v-if="loading" class="text-center py-12">
      <div class="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      <p class="mt-4 text-gray-600">Loading results...</p>
    </div>

    <div v-else-if="error" class="bg-red-50 border border-red-200 rounded-lg p-6">
      <h3 class="text-lg font-semibold text-red-800 mb-2">Error</h3>
      <p class="text-red-700">{{ error }}</p>
    </div>

    <div v-else-if="results">
      <div class="flex justify-between items-center mb-8">
        <h1 class="text-3xl font-bold text-gray-900">Optimization Results</h1>
        <a
          v-if="results.status === 'optimal'"
          :href="downloadUrl"
          class="bg-green-600 text-white px-6 py-2 rounded-lg font-semibold hover:bg-green-700 transition-colors"
        >
          Download Excel Results
        </a>
      </div>


      <CaseStudyResults v-if="results.format === 'case_study' && results.status === 'optimal'" :results="results" />

      <div v-else-if="results.format === 'case_study'" class="bg-white rounded-lg shadow-md p-8">
        <h2 class="text-2xl font-bold text-red-700 mb-2">{{ results.status.toUpperCase() }}</h2>
        <p class="text-gray-700 mb-4">{{ results.error_message }}</p>
        <ul class="list-disc pl-6 text-gray-700 space-y-1">
          <li v-for="s in results.suggestions || []" :key="s">{{ s }}</li>
        </ul>
      </div>

      <div v-else-if="results.status === 'optimal'">
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
          <div class="bg-white rounded-lg shadow-md p-6">
            <div class="text-sm font-medium text-gray-500 mb-1">Status</div>
            <div class="text-2xl font-bold text-green-600">{{ results.status.toUpperCase() }}</div>
          </div>
          
          <div class="bg-white rounded-lg shadow-md p-6">
            <div class="text-sm font-medium text-gray-500 mb-1">Objective Mode</div>
            <div class="text-2xl font-bold text-gray-900">{{ results.objective_mode }}</div>
          </div>
          
          <div class="bg-white rounded-lg shadow-md p-6">
            <div class="text-sm font-medium text-gray-500 mb-1">Objective Value</div>
            <div class="text-2xl font-bold text-gray-900">{{ formatNumber(results.objective_value) }}</div>
          </div>
        </div>

        <div v-if="results.kpis" class="bg-white rounded-lg shadow-md p-8 mb-8">
          <h2 class="text-2xl font-bold text-gray-900 mb-6">Key Performance Indicators</h2>
          <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <div class="border-l-4 border-red-500 pl-4">
              <div class="text-sm font-medium text-gray-500 mb-1">Total Cost</div>
              <div class="text-xl font-bold text-gray-900">{{ formatNumber(results.kpis.total_cost) }}</div>
            </div>
            
            <div class="border-l-4 border-orange-500 pl-4">
              <div class="text-sm font-medium text-gray-500 mb-1">Total Environmental Impact</div>
              <div class="text-xl font-bold text-gray-900">{{ formatNumber(results.kpis.total_env) }}</div>
            </div>
            
            <div class="border-l-4 border-green-500 pl-4">
              <div class="text-sm font-medium text-gray-500 mb-1">Total Quality Score</div>
              <div class="text-xl font-bold text-gray-900">{{ formatNumber(results.kpis.total_quality) }}</div>
            </div>
            
            <div class="border-l-4 border-blue-500 pl-4">
              <div class="text-sm font-medium text-gray-500 mb-1">Total Social Score</div>
              <div class="text-xl font-bold text-gray-900">{{ formatNumber(results.kpis.total_social) }}</div>
            </div>
            
            <div class="border-l-4 border-purple-500 pl-4">
              <div class="text-sm font-medium text-gray-500 mb-1">Average Quality</div>
              <div class="text-xl font-bold text-gray-900">{{ formatNumber(results.kpis.avg_quality) }}</div>
            </div>
            
            <div class="border-l-4 border-pink-500 pl-4">
              <div class="text-sm font-medium text-gray-500 mb-1">Average Social</div>
              <div class="text-xl font-bold text-gray-900">{{ formatNumber(results.kpis.avg_social) }}</div>
            </div>
          </div>
        </div>

        <KPICharts 
          :kpis="results.kpis"
          :flows="results.flows"
          :selected-suppliers="results.selected_suppliers"
        />

        <ConstraintChart 
          :constraint-summary="results.constraint_summary"
        />

        <ResultsTables 
          :selected-suppliers="results.selected_suppliers"
          :flows="results.flows"
          :constraint-summary="results.constraint_summary"
        />
      </div>
      
      <ResultsSummary v-if="results.format !== 'case_study'" :results="results" />
    </div>
  </div>
</template>

<script setup>
const route = useRoute()
const { getDownloadUrl } = useApi()

const runId = route.params.run_id
const results = ref(null)
const loading = ref(true)
const error = ref(null)

const downloadUrl = computed(() => getDownloadUrl(runId))

onMounted(async () => {
  const resultsData = sessionStorage.getItem(`results_${runId}`)
  if (resultsData) {
    try {
      results.value = JSON.parse(resultsData)
    } catch (err) {
      error.value = 'Failed to load results'
    }
  } else {
    error.value = 'No results found. Please run the optimization first.'
  }
  loading.value = false
})

const formatNumber = (num) => {
  if (num === null || num === undefined) return 'N/A'
  return new Intl.NumberFormat('en-US', { 
    minimumFractionDigits: 2,
    maximumFractionDigits: 2 
  }).format(num)
}
</script>
