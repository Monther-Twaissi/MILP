<template>
  <div class="space-y-8 text-gray-800">
    <CaseStudyGlossary />

    <!-- Step 1 -->
    <section class="step">
      <StepHeader n="1" title="Choose a scenario" sub="Each scenario is a row of Table 4.6 in the report. Choosing one fills in all settings below; you can still change any of them." />
      <div class="grid grid-cols-1 md:grid-cols-3 gap-3">
        <button v-for="sc in reportScenarios" :key="sc.id" type="button" @click="pickScenario(sc.id)"
          :class="['text-left rounded-lg border-2 p-4 transition-colors', scenario === sc.id ? 'border-indigo-600 bg-indigo-50' : 'border-gray-200 bg-white hover:border-indigo-300']">
          <div class="font-semibold text-gray-900"><span class="text-indigo-700">{{ sc.id }}</span> · {{ sc.name }}</div>
          <div class="text-sm text-gray-600 mt-1">{{ sc.change }}</div>
        </button>
      </div>
      <p v-if="!scenario" class="mt-3 text-sm text-amber-700">Custom settings: you changed a value, so these settings no longer match a report scenario.</p>
    </section>

    <!-- Step 2 -->
    <section class="step">
      <StepHeader n="2" title="How important is each goal?" sub="The optimizer minimizes one score Z (Eq. 3.1). Each goal gets a weight; a higher weight means the plan cares more about that goal." />
      <div class="bg-gray-50 rounded-lg px-4 py-3 font-mono text-sm text-gray-700 mb-4 overflow-x-auto">
        Z = ω_C × C / C_ref + ω_E × E / E_ref + ω_Q × (1 − Q) + ω_S × (1 − S)
      </div>
      <table class="w-full text-sm">
        <thead class="text-gray-600 border-b">
          <tr><th class="th">Goal</th><th class="th">What it measures</th><th class="th w-32">Weight</th><th class="th w-24 text-right">S0 value</th></tr>
        </thead>
        <tbody class="divide-y divide-gray-100">
          <tr v-for="w in weightFields" :key="w.key" class="align-middle">
            <td class="td"><div class="font-semibold">{{ w.label }}</div><div class="font-mono text-xs text-indigo-700">{{ w.symbol }}</div></td>
            <td class="td text-gray-600">{{ w.help }}</td>
            <td class="td"><input type="number" step="0.05" min="0" max="1" :value="modelValue.weights[w.key]" @input="setWeight(w.key, $event.target.value)" class="input" /></td>
            <td class="td text-right text-gray-500">{{ S0[w.key] }}</td>
          </tr>
        </tbody>
      </table>
      <div :class="['mt-3 text-sm font-medium', weightOk ? 'text-green-700' : 'text-red-600']">
        Sum of weights: {{ weightSum.toFixed(2) }} {{ weightOk ? '✓' : '— must be exactly 1.00 (report Section 3.5)' }}
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mt-6">
        <Field label="Cost scaling reference" symbol="C_ref" unit="JOD" :hint="'Total cost is divided by this number so it can be added to the other goals. Report value: 1,100,000 (Section 4.7).'">
          <input type="number" :value="modelValue.cost_reference" @input="setNum('cost_reference', $event.target.value)" class="input" />
        </Field>
        <Field label="Emission scaling reference" symbol="E_ref" unit="kg CO2e" :hint="'Total emissions are divided by this number. Report value: 1,100,000 (Section 4.7).'">
          <input type="number" :value="modelValue.emission_reference" @input="setNum('emission_reference', $event.target.value)" class="input" />
        </Field>
      </div>
    </section>

    <!-- Step 3 -->
    <section class="step">
      <StepHeader n="3" title="Limits the plan must respect" sub="These are hard rules: a plan that breaks one is not allowed." />
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Field label="Carbon cap for all projects" symbol="E_max · Eq. 3.15" unit="kg CO2e"
          hint="Total emissions of every delivery must not exceed this. Report: 2,050,000 (S0); 1,800,000 in the E1 test.">
          <input type="number" :value="modelValue.e_max" @input="setNum('e_max', $event.target.value)" class="input" />
        </Field>
        <Field label="Minimum share from local suppliers" symbol="ρ_local · Eq. 3.11" unit="0–1"
          hint="Each week, at least this share of each material must come from suppliers in the project's region (only where a local supplier exists). Leave empty to use Local_Sourcing_Minimum_Share from the Excel file (0.40). Report: 0.50 in S4, 0.30 in S5.">
          <input type="number" step="0.05" min="0" max="1" :value="modelValue.rho_local" placeholder="From Excel (0.40)" @input="setNum('rho_local', $event.target.value)" class="input" />
        </Field>
      </div>

      <label class="mt-5 flex items-start gap-3 rounded-lg border border-amber-200 bg-amber-50 p-4 cursor-pointer">
        <input type="checkbox" class="mt-1 h-5 w-5" :checked="modelValue.enforce_lead_time" @change="set('enforce_lead_time', $event.target.checked)" />
        <span>
          <span class="font-semibold text-gray-900">Apply the delivery lead-time limit</span>
          <span class="ml-2 font-mono text-xs text-indigo-700">LT_r,s ≤ LT_max,r · Eq. 3.12</span>
          <span class="block text-sm text-gray-700 mt-1">
            When ticked, a supplier cannot deliver a material if its Lead_Time_Days is longer than the material's Maximum_Lead_Time_Days.
          </span>
          <span class="block text-sm text-amber-800 mt-1">
            Eq. 3.12 includes this rule, but the report's published results (139 routes, Tables 5.1–5.4) were calculated without it.
            Untick it to get the published numbers.
          </span>
        </span>
      </label>
    </section>

    <!-- Step 4 -->
    <section class="step">
      <StepHeader n="4" title="Material price changes (optional)" sub="Raise or lower a material's Base_Material_Price_JOD for every supplier, in percent. Used by the price-shock scenarios P1 and P2. Empty means no change." />
      <table class="w-full text-sm">
        <thead class="text-gray-600 border-b">
          <tr><th class="th">Material</th><th class="th">Unit</th><th class="th w-36">Change (%)</th></tr>
        </thead>
        <tbody class="divide-y divide-gray-100">
          <tr v-for="r in resources" :key="r.id">
            <td class="td"><span class="font-mono text-xs text-gray-500 mr-2">{{ r.id }}</span>{{ pretty(r.name) }}</td>
            <td class="td text-gray-500">{{ pretty(r.unit) }}</td>
            <td class="td"><input type="number" step="1" :value="modelValue.price_adjustments[r.id] ?? ''" placeholder="0" @input="setPrice(r.id, $event.target.value)" class="input" /></td>
          </tr>
        </tbody>
      </table>
    </section>

    <!-- Step 5 -->
    <section class="step">
      <StepHeader n="5" title="Solver" sub="The program that finds the best plan. HiGHS is the engine inside scipy.optimize.milp, which the report used (Section 5.1), and it reproduces the report's numbers." />
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4 items-end">
        <select :value="modelValue.solver" @change="set('solver', $event.target.value)" class="input">
          <option value="highs">HiGHS (recommended)</option>
          <option value="cbc">CBC</option>
          <option value="glpk">GLPK</option>
        </select>
        <button type="button" @click="resetDefaults" class="px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-100">
          Reset everything to the report baseline (S0)
        </button>
      </div>
    </section>

    <!-- Always applied -->
    <section class="step">
      <StepHeader n="i" title="Rules always taken from your Excel file" sub="You don't set these here; change the Excel file to change them." />
      <div class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead class="text-gray-600 border-b">
            <tr><th class="th">Rule</th><th class="th">What it means</th><th class="th">Excel column</th><th class="th">Eq.</th></tr>
          </thead>
          <tbody class="divide-y divide-gray-100 align-top">
            <tr v-for="rule in rules" :key="rule.eq + rule.name">
              <td class="td font-semibold whitespace-nowrap">{{ rule.name }}</td>
              <td class="td text-gray-700">{{ rule.meaning }}</td>
              <td class="td font-mono text-xs text-gray-500">{{ rule.column }}</td>
              <td class="td text-gray-500 whitespace-nowrap">{{ rule.eq }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-if="!transitTimes" class="mt-3 text-sm text-amber-700">
        This file has no Transit_To_&lt;project&gt;_Min columns, so the 90-minute concrete rule can't be checked. The distance limits still apply.
      </p>
    </section>
  </div>
</template>

<script setup>
const props = defineProps({
  modelValue: { type: Object, required: true },
  resourceIds: { type: Array, default: () => [] },
  resourceDetails: { type: Array, default: () => [] },
  transitTimes: { type: Boolean, default: false }
})
const emit = defineEmits(['update:modelValue'])

const StepHeader = (p) => h('div', { class: 'mb-4' }, [
  h('h3', { class: 'text-xl font-bold text-gray-900 flex items-center gap-3' }, [
    h('span', { class: 'inline-flex h-8 w-8 items-center justify-center rounded-full bg-indigo-600 text-white text-sm' }, p.n), p.title]),
  h('p', { class: 'text-sm text-gray-600 mt-1 ml-11' }, p.sub)
])
StepHeader.props = ['n', 'title', 'sub']

const Field = (p, { slots }) => h('div', { class: 'rounded-lg border border-gray-200 p-4 bg-white' }, [
  h('div', { class: 'flex items-baseline justify-between gap-2 mb-2' }, [
    h('label', { class: 'font-semibold text-gray-900' }, p.label),
    h('span', { class: 'text-xs text-gray-500 whitespace-nowrap' }, p.unit)]),
  h('div', { class: 'font-mono text-xs text-indigo-700 mb-2' }, p.symbol),
  slots.default?.(),
  h('p', { class: 'text-sm text-gray-600 mt-2' }, p.hint)
])
Field.props = ['label', 'symbol', 'unit', 'hint']

const S0 = { wC: 0.4, wE: 0.25, wQ: 0.2, wS: 0.15 }
const scenario = ref('S0')
const weightFields = [
  { key: 'wC', label: 'Cost', symbol: 'ω_C', help: 'Total cost C: material + transport + fixed compliance (JOD), divided by C_ref.' },
  { key: 'wE', label: 'Emissions', symbol: 'ω_E', help: 'Total carbon E (kg CO2e), divided by E_ref.' },
  { key: 'wQ', label: 'Quality', symbol: 'ω_Q', help: 'Quality shortfall 1 − Q, where Q is the average supplier quality score (0–1).' },
  { key: 'wS', label: 'Safety / social', symbol: 'ω_S', help: 'Safety shortfall 1 − S, where S is the average supplier safety score (0–1).' }
]
const rules = [
  { name: 'Meet weekly demand', meaning: 'Every project gets exactly the units it needs each week (no stock kept).', column: 'Weekly_Demand_20_Weeks_Units', eq: '3.7' },
  { name: 'Supplier capacity', meaning: 'A supplier can deliver at most 20 × its weekly capacity of a material over the whole period, and only if it is activated.', column: 'Weekly_Supply_Capacity_Units', eq: '3.8' },
  { name: 'Max suppliers per material', meaning: 'At most this many suppliers can be activated for one material (3 in the report).', column: 'Maximum_Suppliers_Allowed', eq: '3.9' },
  { name: 'Project budget', meaning: 'Material + transport + fixed compliance cost of a project must not exceed its budget.', column: 'Budget_Ceiling_Jordanian_Dinars, Fixed_Compliance_Cost_Jordanian_Dinars', eq: '3.10' },
  { name: 'Haul distance', meaning: 'No delivery longer than the material\'s maximum distance (150 km general, 120 km blocks, 65 km ready-mix concrete).', column: 'Maximum_Haul_Distance_Kilometers', eq: '3.12' },
  { name: 'Concrete transit time', meaning: 'Ready-mix concrete cannot travel longer than 90 minutes to the site.', column: 'Maximum_Concrete_Transit_Minutes, Transit_To_<project>_Min', eq: '3.12' },
  { name: 'Quality floor', meaning: 'Each project\'s average supplier quality must reach its minimum.', column: 'Quality_Minimum_Floor', eq: '3.13' },
  { name: 'Safety floor', meaning: 'Each project\'s average supplier safety score must reach its minimum.', column: 'Social_Safety_Minimum_Floor', eq: '3.14' }
]

const resources = computed(() => props.resourceDetails.length
  ? props.resourceDetails
  : props.resourceIds.map(id => ({ id, name: '', unit: '' })))
const weightSum = computed(() => Object.values(props.modelValue.weights).reduce((a, b) => a + (Number(b) || 0), 0))
const weightOk = computed(() => Math.abs(weightSum.value - 1) < 1e-6)

const pickScenario = (id) => { scenario.value = id; emit('update:modelValue', scenarioConfig(id, props.modelValue)) }
const resetDefaults = () => { scenario.value = 'S0'; emit('update:modelValue', defaultCaseStudyConfig()) }
const set = (key, val) => emit('update:modelValue', { ...props.modelValue, [key]: val })
const setCustom = (key, val) => { scenario.value = ''; set(key, val) }
const setNum = (key, val) => setCustom(key, val === '' ? null : parseFloat(val))
const setWeight = (key, val) => setCustom('weights', { ...props.modelValue.weights, [key]: parseFloat(val) || 0 })
const setPrice = (r, val) => {
  const next = { ...props.modelValue.price_adjustments }
  if (val === '' || Number(val) === 0) delete next[r]
  else next[r] = parseFloat(val)
  setCustom('price_adjustments', next)
}
</script>

<style scoped>
.step { @apply bg-white border border-gray-200 rounded-xl p-6; }
.input { @apply w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500; }
.th { @apply py-2 pr-4 text-left font-semibold; }
.td { @apply py-3 pr-4; }
</style>
