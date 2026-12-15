<template>
  <div>
    <div 
      @dragover.prevent="dragOver = true"
      @dragleave.prevent="dragOver = false"
      @drop.prevent="handleDrop"
      :class="[
        'border-2 border-dashed rounded-lg text-center transition-colors', runSummary ? 'p-4 md:p-6' : 'p-12',
        dragOver ? 'border-primary-500 bg-primary-50' : 'border-gray-300 bg-gray-50',
        uploading ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer hover:border-primary-400'
      ]"
      @click="!uploading && $refs.fileInput.click()"
    >
      <input
        ref="fileInput"
        type="file"
        accept=".xlsx,.xls"
        @change="handleFileChange"
        class="hidden"
        :disabled="uploading"
      />
      
      <div v-if="!runSummary">
        <svg class="mx-auto h-16 w-16 text-gray-400 mb-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
        </svg>
        <p class="text-lg font-medium text-gray-900 mb-2">
          {{ uploading ? 'Uploading...' : 'Upload Excel File' }}
        </p>
        <p class="text-sm text-gray-600">
          Drag and drop or click to select your Excel file (.xlsx)
        </p>
      </div>
      
      <div v-else class="text-left">
        <div class="flex items-center justify-between mb-4">
          <h3 class="text-lg font-semibold text-gray-900">File Uploaded Successfully</h3>
          <svg class="h-8 w-8 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
        </div>
        <div class="grid grid-cols-2 gap-4 text-sm">
          <div>
            <span class="font-medium text-gray-700">Projects:</span>
            <span class="ml-2 text-gray-900">{{ runSummary.projects }}</span>
          </div>
          <div>
            <span class="font-medium text-gray-700">Resources:</span>
            <span class="ml-2 text-gray-900">{{ runSummary.resources }}</span>
          </div>
          <div>
            <span class="font-medium text-gray-700">Suppliers:</span>
            <span class="ml-2 text-gray-900">{{ runSummary.suppliers }}</span>
          </div>
          <div>
            <span class="font-medium text-gray-700">{{ runSummary.format === 'case_study' ? 'Planning weeks:' : 'Periods:' }}</span>
            <span class="ml-2 text-gray-900">{{ runSummary.periods }}</span>
          </div>
          <div>
            <span class="font-medium text-gray-700">Demand Records:</span>
            <span class="ml-2 text-gray-900">{{ runSummary.demand_records }}</span>
          </div>
          <div>
            <span class="font-medium text-gray-700">Supply Records:</span>
            <span class="ml-2 text-gray-900">{{ runSummary.supply_records }}</span>
          </div>
        </div>
        <div v-if="runSummary.project_details" class="mt-6 overflow-x-auto" @click.stop>
          <h4 class="text-base font-semibold text-gray-900 mb-1">Projects in the file</h4>
          <p class="text-sm text-gray-600 mb-2">Budgets, fixed costs and minimum scores the plan must respect for each project.</p>
          <table class="min-w-full text-sm bg-white rounded border">
            <thead class="text-gray-700 bg-gray-100">
              <tr>
                <th class="up-th text-left">Project</th>
                <th class="up-th text-right">Size<div class="up-u">floors · apartments · m²</div></th>
                <th class="up-th text-right" title="Budget_Ceiling_Jordanian_Dinars">Budget B_i<div class="up-u">JOD</div></th>
                <th class="up-th text-right" title="Fixed_Compliance_Cost_Jordanian_Dinars">Fixed cost RC_i<div class="up-u">JOD</div></th>
                <th class="up-th text-right" title="Quality_Minimum_Floor">Min quality<div class="up-u">Q_min (0–1)</div></th>
                <th class="up-th text-right" title="Social_Safety_Minimum_Floor">Min safety<div class="up-u">S_min (0–1)</div></th>
                <th class="up-th text-right" title="Local_Sourcing_Minimum_Share">Min local share<div class="up-u">ρ_local</div></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="p in runSummary.project_details" :key="p.id" class="border-t">
                <td class="up-td"><div class="font-medium">{{ pretty(p.name) || p.id }}</div><div class="text-xs text-gray-500">{{ p.id }} · {{ pretty(p.region) }}</div></td>
                <td class="up-td text-right">{{ p.floors }} · {{ p.apartments }} · {{ p.gfa_m2 }}</td>
                <td class="up-td text-right">{{ p.budget.toLocaleString() }}</td>
                <td class="up-td text-right">{{ p.fixed_cost.toLocaleString() }}</td>
                <td class="up-td text-right">{{ p.quality_floor }}</td>
                <td class="up-td text-right">{{ p.social_floor }}</td>
                <td class="up-td text-right">{{ p.local_share }}</td>
              </tr>
            </tbody>
          </table>
          <template v-if="runSummary.resource_details">
            <h4 class="text-base font-semibold text-gray-900 mt-6 mb-1">Materials in the file</h4>
            <p class="text-sm text-gray-600 mb-2">Limits for each material (Eqs. 3.9 and 3.12). A dash means the limit does not apply.</p>
            <table class="min-w-full text-sm bg-white rounded border">
              <thead class="text-gray-700 bg-gray-100">
                <tr>
                  <th class="up-th text-left">Material</th>
                  <th class="up-th text-right" title="Maximum_Suppliers_Allowed">Max suppliers</th>
                  <th class="up-th text-right" title="Maximum_Haul_Distance_Kilometers">Max distance<div class="up-u">km</div></th>
                  <th class="up-th text-right" title="Maximum_Lead_Time_Days">Max lead time<div class="up-u">days</div></th>
                  <th class="up-th text-right" title="Maximum_Concrete_Transit_Minutes">Max transit<div class="up-u">minutes</div></th>
                  <th class="up-th text-right" title="Unit_Weight_Lambda">Unit weight λ</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="r in runSummary.resource_details" :key="r.id" class="border-t">
                  <td class="up-td"><div class="font-medium">{{ pretty(r.name) }}</div><div class="text-xs text-gray-500">{{ r.id }} · {{ pretty(r.unit) }}</div></td>
                  <td class="up-td text-right">{{ r.max_suppliers }}</td>
                  <td class="up-td text-right">{{ r.max_haul_km }}</td>
                  <td class="up-td text-right">{{ r.max_lead_days }}</td>
                  <td class="up-td text-right">{{ r.max_transit_min || '—' }}</td>
                  <td class="up-td text-right">{{ r.lambda }}</td>
                </tr>
              </tbody>
            </table>
          </template>
          <p class="text-sm mt-3" :class="runSummary.transit_times ? 'text-green-700' : 'text-amber-700'">
            {{ runSummary.transit_times ? 'Transit times (Transit_To_<project>_Min) found: 90-minute concrete rule is checked.' : 'No Transit_To_<project>_Min columns: the concrete transit-minute rule cannot be checked (distance limits still apply).' }}
          </p>
          <p class="text-xs text-gray-500 mt-2">Sheets detected: {{ Object.entries(runSummary.sheet_names).map(([k, v]) => `${k} → ${v}`).join(', ') }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  uploading: Boolean,
  runSummary: Object
})

const emit = defineEmits(['file-selected'])

const dragOver = ref(false)

const handleFileChange = (event) => {
  const file = event.target.files[0]
  if (file) {
    emit('file-selected', file)
  }
}

const handleDrop = (event) => {
  dragOver.value = false
  const file = event.dataTransfer.files[0]
  if (file && (file.name.endsWith('.xlsx') || file.name.endsWith('.xls'))) {
    emit('file-selected', file)
  }
}
</script>

<style scoped>
.up-th { @apply px-3 py-2 font-semibold align-bottom whitespace-nowrap; }
.up-u { @apply text-xs font-normal text-gray-500; }
.up-td { @apply px-3 py-2 align-top; }
</style>
