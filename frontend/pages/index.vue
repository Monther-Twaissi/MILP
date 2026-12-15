<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
    <div class="text-center mb-12">
      <h1 class="text-4xl font-bold text-gray-900 mb-4">
        Supply Chain Optimization
      </h1>
      <p class="text-lg text-gray-600 mb-4">
        Upload your Excel file and configure optimization parameters
      </p>
      <NuxtLink 
        to="/guide" 
        class="inline-flex items-center px-6 py-3 bg-blue-600 text-white font-semibold rounded-lg hover:bg-blue-700 transition-colors shadow-md"
      >
        <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
        </svg>
        View User Guide
      </NuxtLink>
    </div>

    <div v-if="error" class="mb-6 bg-red-50 border border-red-200 rounded-lg p-4">
      <div class="flex">
        <div class="flex-shrink-0">
          <svg class="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
            <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
          </svg>
        </div>
        <div class="ml-3">
          <h3 class="text-sm font-medium text-red-800">Error</h3>
          <div class="mt-2 text-sm text-red-700">
            {{ error }}
          </div>
        </div>
      </div>
    </div>

    <div class="bg-white rounded-lg shadow-md p-8 mb-8">
      <UploadBox 
        @file-selected="handleFileSelected"
        :uploading="uploading"
        :run-summary="runSummary"
      />
    </div>

    <div v-if="runId && isCaseStudy" class="bg-gray-100 rounded-xl p-6 md:p-8">
      <h2 class="text-2xl font-bold text-gray-900 mb-1">Optimization Configuration</h2>
      <p class="text-gray-600 mb-6">Follow steps 1–5, then press Run Optimization. Defaults are the report's baseline scenario S0.</p>
      <CaseStudyForm v-model="caseConfig" :resource-ids="runSummary.resource_ids" :resource-details="runSummary.resource_details || []" :transit-times="!!runSummary.transit_times" class="mb-6" />
      <button
        @click="handleSolve"
        :disabled="solving"
        class="w-full bg-primary-600 text-white py-3 px-6 rounded-lg font-semibold hover:bg-primary-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
      >
        {{ solving ? 'Solving...' : 'Run Optimization' }}
      </button>
    </div>

    <div v-else-if="runId" class="bg-white rounded-lg shadow-md p-8">
      <h2 class="text-2xl font-bold text-gray-900 mb-6">Optimization Configuration</h2>
      
      <ObjectiveSelector 
        v-model="objectiveMode"
        class="mb-6"
      />

      <div v-if="objectiveMode === 'weighted'" class="mb-6">
        <WeightsForm v-model="weights" />
      </div>

      <div class="mb-6">
        <EpsilonForm 
          v-model:budget="budget"
          v-model:e-max="eMax"
          v-model:q-min="qMin"
          v-model:s-min="sMin"
          v-model:k-default="kDefault"
        />
      </div>

      <div class="mb-6">
        <label class="block text-sm font-medium text-gray-700 mb-2">
          Solver
        </label>
        <select 
          v-model="solver"
          class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
        >
          <option value="cbc">CBC (default, open-source)</option>
          <option value="glpk">GLPK</option>
          <option value="gurobi">Gurobi (requires license)</option>
        </select>
      </div>

      <button
        @click="handleSolve"
        :disabled="solving"
        class="w-full bg-primary-600 text-white py-3 px-6 rounded-lg font-semibold hover:bg-primary-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
      >
        {{ solving ? 'Solving...' : 'Run Optimization' }}
      </button>
    </div>
  </div>
</template>

<script setup>
const { createRun, solveRun } = useApi()

const runId = ref(null)
const runSummary = ref(null)
const uploading = ref(false)
const solving = ref(false)
const error = ref(null)

const objectiveMode = ref('epsilon')
const weights = ref({
  wC: 1.0,
  wE: 0.5,
  wQ: 0.3,
  wS: 0.2
})
const budget = ref(null)
const eMax = ref(null)
const qMin = ref(null)
const sMin = ref(null)
const kDefault = ref(null)
const solver = ref('cbc')
const caseConfig = ref(defaultCaseStudyConfig())
const isCaseStudy = computed(() => runSummary.value?.format === 'case_study')

const handleFileSelected = async (file) => {
  error.value = null
  uploading.value = true
  
  try {
    const result = await createRun(file)
    runId.value = result.run_id
    runSummary.value = result.summary
  } catch (err) {
    error.value = err.message
  } finally {
    uploading.value = false
  }
}

const handleSolve = async () => {
  error.value = null
  solving.value = true
  
  try {
    const solveRequest = isCaseStudy.value ? { ...caseConfig.value } : {
      objective_mode: objectiveMode.value,
      solver: solver.value,
      budget: budget.value,
      e_max: eMax.value,
      q_min: qMin.value,
      s_min: sMin.value,
      k_default: kDefault.value
    }
    
    if (!isCaseStudy.value && objectiveMode.value === 'weighted') {
      solveRequest.weights = weights.value
    }
    
    const result = await solveRun(runId.value, solveRequest)
    
    sessionStorage.setItem(`results_${runId.value}`, JSON.stringify(result))
    
    navigateTo(`/results/${runId.value}`)
  } catch (err) {
    error.value = err.message
  } finally {
    solving.value = false
  }
}
</script>
