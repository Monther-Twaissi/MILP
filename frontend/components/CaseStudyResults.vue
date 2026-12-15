<template>
  <div class="space-y-8 text-gray-800">
    <section class="card">
      <h2 class="title">Summary</h2>
      <p class="sub">The best plan found for your settings. Hover a column title in the tables below to see what it means.</p>
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div v-for="c in cards" :key="c.label" :class="['rounded-lg border p-4 border-l-4', c.color]">
          <div class="text-sm font-semibold text-gray-700">{{ c.label }} <span class="font-mono text-xs text-indigo-700 font-normal">{{ c.symbol }}</span></div>
          <div class="text-2xl font-bold text-gray-900 mt-1">{{ c.value }}</div>
          <div class="text-sm text-gray-600 mt-1">{{ c.help }}</div>
          <div v-if="c.sub" class="text-xs text-gray-500 mt-2">{{ c.sub }}</div>
        </div>
      </div>
    </section>

    <CaseStudyGlossary />

    <section class="card">
      <h2 class="title">How the objective score Z is made up</h2>
      <p class="sub">Z = ω_C × C / C_ref + ω_E × E / E_ref + ω_Q × (1 − Q) + ω_S × (1 − S) (Eq. 3.1). Lower is better.</p>
      <table class="w-full text-sm">
        <thead class="thead"><tr><th class="th">Part</th><th class="th">Calculation</th><th class="th text-right">Value</th><th class="th text-right">Share of Z</th></tr></thead>
        <tbody class="divide-y divide-gray-100">
          <tr v-for="t in zRows" :key="t.name">
            <td class="td font-semibold">{{ t.name }}</td>
            <td class="td font-mono text-xs text-gray-600">{{ t.calc }}</td>
            <td class="td text-right">{{ fmt(t.value, 4) }}</td>
            <td class="td text-right text-gray-500">{{ pct(t.value / results.objective_value) }}</td>
          </tr>
          <tr class="font-bold"><td class="td">Z</td><td class="td"></td><td class="td text-right">{{ fmt(results.objective_value, 4) }}</td><td class="td text-right">100%</td></tr>
        </tbody>
      </table>
    </section>

    <section class="card">
      <h2 class="title">Projects</h2>
      <p class="sub">Cost and scores of each project. A green ✓ means the project meets its minimum from the Excel file.</p>
      <div class="overflow-x-auto">
        <table class="min-w-full text-sm">
          <thead class="thead">
            <tr>
              <th v-for="h in projectHeads" :key="h.t" :class="['th', h.r && 'text-right']" :title="h.tip">{{ h.t }}<div class="unit">{{ h.u }}</div></th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-100">
            <tr v-for="p in results.projects" :key="p.project_id">
              <td class="td"><div class="font-semibold">{{ pretty(p.project_name) || p.project_id }}</div><div class="text-xs text-gray-500">{{ p.project_id }} · {{ pretty(p.region) }}</div></td>
              <td class="td text-right">{{ fmt(p.material_cost) }}</td>
              <td class="td text-right">{{ fmt(p.transport_cost) }}</td>
              <td class="td text-right">{{ fmt(p.fixed_compliance_cost) }}</td>
              <td class="td text-right font-semibold">{{ fmt(p.total_cost) }}</td>
              <td class="td text-right">{{ pct(p.budget_utilization) }}<div class="text-xs text-gray-500">of {{ fmt(p.budget, 0) }}</div></td>
              <td class="td text-right">{{ fmt(p.emissions_kg, 0) }}</td>
              <td class="td text-right"><Check :ok="p.quality >= p.quality_floor - 1e-9" />{{ fmt(p.quality, 4) }}<div class="text-xs text-gray-500">min {{ p.quality_floor }}</div></td>
              <td class="td text-right"><Check :ok="p.social >= p.social_floor - 1e-9" />{{ fmt(p.social, 4) }}<div class="text-xs text-gray-500">min {{ p.social_floor }}</div></td>
              <td class="td text-right">{{ pct(p.local_share) }}<div class="text-xs text-gray-500">floor {{ pct(p.local_share_floor, 0) }} per material</div></td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2 class="title">Charts</h2>
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div><canvas ref="projectChart"></canvas></div>
        <div class="max-w-sm mx-auto w-full"><canvas ref="supplierChart"></canvas></div>
      </div>
    </section>

    <section class="card">
      <h2 class="title">Which suppliers are used for each material</h2>
      <p class="sub">Suppliers activated by the plan (y_r,s = 1), how much they deliver in total over {{ s.planning_weeks }} weeks, and how much of their capacity that uses.</p>
      <div class="overflow-x-auto">
        <table class="min-w-full text-sm">
          <thead class="thead">
            <tr>
              <th class="th">Material</th><th class="th">Supplier</th>
              <th class="th text-right" title="Total units delivered to all projects over the planning period">Delivered<div class="unit">units, all weeks</div></th>
              <th class="th text-right" title="Cap_r,s = weeks × Weekly_Supply_Capacity_Units (Eq. 3.8)">Capacity<div class="unit">units, all weeks</div></th>
              <th class="th text-right" title="Delivered ÷ capacity">Capacity used</th>
              <th class="th text-right" title="Active suppliers for this material ÷ Maximum_Suppliers_Allowed (Eq. 3.9)">Suppliers / max</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-100">
            <tr v-for="(x, idx) in results.selected_suppliers" :key="x.resource_id + x.supplier_id" :class="idx > 0 && results.selected_suppliers[idx - 1].resource_id === x.resource_id ? '' : 'border-t-2 border-gray-200'">
              <td class="td"><template v-if="idx === 0 || results.selected_suppliers[idx - 1].resource_id !== x.resource_id"><div class="font-semibold">{{ pretty(x.resource_name) }}</div><div class="text-xs text-gray-500">{{ x.resource_id }} · {{ unitOf(x.resource_id) }}</div></template></td>
              <td class="td"><div>{{ pretty(x.supplier_name) }}</div><div class="text-xs text-gray-500">{{ x.supplier_id }}</div></td>
              <td class="td text-right">{{ fmt(x.quantity) }}</td>
              <td class="td text-right">{{ fmt(x.capacity, 0) }}</td>
              <td class="td text-right">{{ pct(x.capacity_utilization) }}</td>
              <td class="td text-right">{{ cs.suppliers_per_resource?.[x.resource_id] }} / {{ cs.max_suppliers_per_resource?.[x.resource_id] }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <div class="flex flex-wrap items-center justify-between gap-3 mb-2">
        <h2 class="title mb-0">Delivery plan ({{ filteredFlows.length }} deliveries)</h2>
        <div class="flex gap-2">
          <select v-model="projectFilter" class="border border-gray-300 rounded-lg px-3 py-1 text-sm">
            <option value="">All projects</option>
            <option v-for="p in results.projects" :key="p.project_id" :value="p.project_id">{{ p.project_id }}</option>
          </select>
          <select v-model="resourceFilter" class="border border-gray-300 rounded-lg px-3 py-1 text-sm">
            <option value="">All materials</option>
            <option v-for="r in resourceIds" :key="r" :value="r">{{ r }} {{ nameOf(r) }}</option>
          </select>
        </div>
      </div>
      <p class="sub">Each row: one supplier delivering one material to one project (the quantities x_i,r,s,t). Demand is the same every week, so the weekly amount is the total ÷ {{ s.planning_weeks }}.</p>
      <div class="overflow-x-auto max-h-[36rem]">
        <table class="min-w-full text-sm">
          <thead class="thead sticky top-0 bg-white">
            <tr>
              <th v-for="h in flowHeads" :key="h.t" :class="['th', h.r && 'text-right']" :title="h.tip">{{ h.t }}<div class="unit">{{ h.u }}</div></th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-100">
            <tr v-for="f in filteredFlows" :key="f.project_id + f.resource_id + f.supplier_id">
              <td class="td whitespace-nowrap">{{ f.project_id }}</td>
              <td class="td min-w-[13rem]"><div>{{ pretty(f.resource_name) }}</div><div class="text-xs text-gray-500">{{ f.resource_id }} · {{ pretty(f.unit) }}</div></td>
              <td class="td min-w-[12rem]"><div>{{ pretty(f.supplier_name) }}</div><div class="text-xs text-gray-500">{{ f.supplier_id }}</div></td>
              <td class="td text-right">{{ fmt(f.quantity) }}</td>
              <td class="td text-right">{{ fmt(f.weekly_quantity) }}</td>
              <td class="td text-right">{{ pct(f.share_of_demand) }}</td>
              <td class="td text-right">{{ f.distance_km }}</td>
              <td v-if="s.transit_times_available" class="td text-right">{{ f.transit_min }}</td>
              <td class="td text-right">{{ fmt(f.unit_delivered_cost, 3) }}<div class="text-xs text-gray-500">{{ fmt(f.unit_base_price) }} + {{ fmt(f.unit_transport_cost, 3) }}</div></td>
              <td class="td text-right font-semibold">{{ fmt(f.total_cost) }}</td>
              <td class="td text-right">{{ fmt(f.emissions_kg, 0) }}</td>
              <td class="td">{{ f.local ? 'Yes' : 'No' }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <details v-if="results.excluded_arcs?.length" class="card">
      <summary class="title cursor-pointer mb-0">Routes not allowed ({{ results.excluded_arcs.length }})</summary>
      <p class="sub mt-2">Supplier-to-project routes removed before solving because they break Eq. 3.12 (distance, concrete transit time, or lead time).</p>
      <table class="min-w-full text-sm">
        <thead class="thead"><tr><th class="th">Project</th><th class="th">Material</th><th class="th">Supplier</th><th class="th">Why it is not allowed</th></tr></thead>
        <tbody class="divide-y divide-gray-100">
          <tr v-for="e in results.excluded_arcs" :key="e.project_id + e.resource_id + e.supplier_id">
            <td class="td">{{ e.project_id }}</td>
            <td class="td">{{ pretty(e.resource_name) || e.resource_id }} <span class="text-xs text-gray-500">{{ e.resource_id }}</span></td>
            <td class="td">{{ pretty(e.supplier_name) || e.supplier_id }} <span class="text-xs text-gray-500">{{ e.supplier_id }}</span></td>
            <td class="td">{{ e.reason }}</td>
          </tr>
        </tbody>
      </table>
    </details>

    <section class="card">
      <h2 class="title">Settings used for this run</h2>
      <dl class="grid grid-cols-1 md:grid-cols-2 gap-x-8 gap-y-3 text-sm">
        <div v-for="row in settingRows" :key="row.k" class="flex justify-between gap-4 border-b border-gray-100 pb-2">
          <dt class="text-gray-600">{{ row.k }}</dt><dd class="font-semibold text-right">{{ row.v }}</dd>
        </div>
      </dl>
    </section>

  </div>
</template>

<script setup>
import { Chart, registerables } from 'chart.js'

Chart.register(...registerables)

const props = defineProps({ results: { type: Object, required: true } })

const Check = (p) => h('span', { class: p.ok ? 'text-green-600 mr-1' : 'text-red-600 mr-1' }, p.ok ? '✓' : '✗')
Check.props = ['ok']

const projectChart = ref(null)
const supplierChart = ref(null)
const projectFilter = ref('')
const resourceFilter = ref('')

const k = computed(() => props.results.kpis)
const s = computed(() => props.results.settings || {})
const cs = computed(() => props.results.constraint_summary || {})
const resourceIds = computed(() => [...new Set(props.results.flows.map(f => f.resource_id))].sort())
const filteredFlows = computed(() => props.results.flows.filter(f =>
  (!projectFilter.value || f.project_id === projectFilter.value) && (!resourceFilter.value || f.resource_id === resourceFilter.value)))
const nameOf = (r) => pretty(props.results.flows.find(f => f.resource_id === r)?.resource_name)
const unitOf = (r) => pretty(props.results.flows.find(f => f.resource_id === r)?.unit)

const zt = computed(() => k.value.objective_terms || {})
const w = computed(() => s.value.weights || {})
const zRows = computed(() => [
  { name: 'Cost', calc: `${w.value.wC} × ${fmt(k.value.total_cost, 0)} / ${fmt(s.value.cost_reference_used, 0)}`, value: zt.value.cost },
  { name: 'Emissions', calc: `${w.value.wE} × ${fmt(k.value.total_env, 0)} / ${fmt(s.value.emission_reference_used, 0)}`, value: zt.value.emissions },
  { name: 'Quality shortfall', calc: `${w.value.wQ} × (1 − ${fmt(k.value.avg_quality, 4)})`, value: zt.value.quality },
  { name: 'Safety shortfall', calc: `${w.value.wS} × (1 − ${fmt(k.value.avg_social, 4)})`, value: zt.value.social }
])

const cards = computed(() => [
  { label: 'Objective score', symbol: 'Z', value: fmt(props.results.objective_value, 4), help: 'The single number the optimizer minimizes. Lower is better.', color: 'border-l-indigo-500' },
  { label: 'Total cost', symbol: 'C', value: `${fmt(k.value.total_cost)} JOD`, help: 'Material + transport + fixed compliance, all projects.', sub: `Material ${fmt(k.value.material_cost)} · Transport ${fmt(k.value.transport_cost)} · Compliance ${fmt(k.value.fixed_compliance_cost)}`, color: 'border-l-red-500' },
  { label: 'Budget used', symbol: 'C / ΣB_i', value: pct(k.value.budget_utilization, 2), help: 'Total cost as a share of all project budgets.', sub: `Budgets: ${fmt(k.value.total_budget, 0)} JOD`, color: 'border-l-gray-400' },
  { label: 'Carbon emissions', symbol: 'E', value: `${fmt(k.value.total_env, 0)} kg`, help: 'Total kg CO2e of all deliveries.', sub: `Cap E_max ${fmt(s.value.e_max, 0)} · E / E_ref = ${fmt(k.value.emission_index, 4)}`, color: 'border-l-orange-500' },
  { label: 'Quality', symbol: 'Q', value: fmt(k.value.avg_quality, 4), help: 'Average supplier quality score of all delivered units (0–1, higher is better).', color: 'border-l-green-500' },
  { label: 'Safety / social', symbol: 'S', value: fmt(k.value.avg_social, 4), help: 'Average supplier safety score of all delivered units (0–1, higher is better).', color: 'border-l-blue-500' },
  { label: 'Local sourcing', symbol: 'L(i)', value: pct(k.value.local_share), help: 'Share of all units bought from suppliers in the project\'s own region.', color: 'border-l-purple-500' },
  { label: 'Allowed routes', symbol: 'Eq. 3.12', value: props.results.feasible_arcs, help: 'Supplier–material–project routes the optimizer could use.', sub: `${props.results.excluded_arcs?.length || 0} routes not allowed`, color: 'border-l-gray-400' }
])

const projectHeads = [
  { t: 'Project', u: '' },
  { t: 'Material', u: 'JOD', r: 1, tip: 'Σ Base_Material_Price_JOD × quantity' },
  { t: 'Transport', u: 'JOD', r: 1, tip: 'Σ Transport_Cost_Per_Unit_Per_Km_JOD × distance × quantity' },
  { t: 'Compliance', u: 'JOD', r: 1, tip: 'Fixed_Compliance_Cost_Jordanian_Dinars (RC_i)' },
  { t: 'Total cost', u: 'JOD', r: 1, tip: 'Material + transport + compliance; must be ≤ budget (Eq. 3.10)' },
  { t: 'Budget used', u: '% of B_i', r: 1, tip: 'Total cost ÷ Budget_Ceiling_Jordanian_Dinars' },
  { t: 'Emissions', u: 'kg CO2e', r: 1, tip: 'Σ emission factor × quantity' },
  { t: 'Quality', u: 'Q_i (0–1)', r: 1, tip: 'Average supplier quality; must be ≥ Quality_Minimum_Floor (Eq. 3.13)' },
  { t: 'Safety', u: 'S_i (0–1)', r: 1, tip: 'Average supplier safety score; must be ≥ Social_Safety_Minimum_Floor (Eq. 3.14)' },
  { t: 'Local', u: '% of units', r: 1, tip: 'Share of units from suppliers in the project region. The floor (Eq. 3.11) applies to each material that has a local supplier.' }
]
const flowHeads = computed(() => [
  { t: 'Project', u: '' },
  { t: 'Material', u: '' },
  { t: 'Supplier', u: '' },
  { t: 'Total', u: 'units', r: 1, tip: 'Units delivered over the whole planning period' },
  { t: 'Per week', u: 'units', r: 1, tip: 'Total ÷ planning weeks' },
  { t: 'Share', u: '% of demand', r: 1, tip: 'Share of this project\'s demand for the material' },
  { t: 'Distance', u: 'km', r: 1, tip: 'Distance_To_<project>_Km' },
  ...(s.value.transit_times_available ? [{ t: 'Transit', u: 'min', r: 1, tip: 'Transit_To_<project>_Min' }] : []),
  { t: 'Unit cost', u: 'JOD = price + transport', r: 1, tip: 'c_i,r,s,t = base price + transport cost per km × distance' },
  { t: 'Cost', u: 'JOD', r: 1, tip: 'Unit cost × total units' },
  { t: 'Emissions', u: 'kg CO2e', r: 1, tip: 'Emission factor × total units' },
  { t: 'Local', u: 'same region', tip: 'Supplier is in the project\'s Service_Region_Name' }
])

const settingRows = computed(() => [
  { k: 'Weights cost / emissions / quality / safety (ω_C, ω_E, ω_Q, ω_S)', v: ['wC', 'wE', 'wQ', 'wS'].map(x => w.value[x]).join(' / ') },
  { k: 'Cost scaling reference C_ref', v: `${fmt(s.value.cost_reference_used, 0)} JOD` },
  { k: 'Emission scaling reference E_ref', v: `${fmt(s.value.emission_reference_used, 0)} kg` },
  { k: 'Carbon cap E_max', v: `${fmt(s.value.e_max, 0)} kg` },
  { k: 'Local sourcing floor ρ_local', v: s.value.rho_local ?? 'From Excel (Local_Sourcing_Minimum_Share)' },
  { k: 'Lead-time limit (Eq. 3.12)', v: s.value.enforce_lead_time ? 'Applied' : 'Not applied (as in published results)' },
  { k: '90-minute concrete rule', v: s.value.transit_times_available ? 'Checked with Excel transit times' : 'Not checked (no transit columns)' },
  { k: 'Planning period', v: `${s.value.planning_weeks} weeks` },
  { k: 'Material price changes', v: Object.entries(s.value.price_adjustments || {}).map(([r, v]) => `${r} ${v > 0 ? '+' : ''}${v}%`).join(', ') || 'None' },
  { k: 'Solver', v: s.value.solver }
])

onMounted(() => {
  const projects = props.results.projects
  new Chart(projectChart.value, {
    type: 'bar',
    data: {
      labels: projects.map(p => p.project_id),
      datasets: [
        { label: 'Material', data: projects.map(p => p.material_cost), backgroundColor: '#3b82f6' },
        { label: 'Transport', data: projects.map(p => p.transport_cost), backgroundColor: '#f59e0b' },
        { label: 'Fixed compliance', data: projects.map(p => p.fixed_compliance_cost), backgroundColor: '#9ca3af' },
        { label: 'Budget', data: projects.map(p => p.budget), type: 'line', borderColor: '#ef4444', backgroundColor: '#ef4444', stack: 'budget' }
      ]
    },
    options: { plugins: { title: { display: true, text: 'Cost of each project vs its budget (JOD)' } }, scales: { x: { stacked: true }, y: { stacked: true } } }
  })

  const bySupplier = {}
  const names = {}
  for (const f of props.results.flows) {
    bySupplier[f.supplier_id] = (bySupplier[f.supplier_id] || 0) + f.total_cost
    names[f.supplier_id] = pretty(f.supplier_name)
  }
  const ids = Object.keys(bySupplier).sort()
  new Chart(supplierChart.value, {
    type: 'doughnut',
    data: {
      labels: ids.map(i => `${i} ${names[i]}`),
      datasets: [{ data: ids.map(i => bySupplier[i]), backgroundColor: ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4'] }]
    },
    options: { plugins: { title: { display: true, text: 'Money spent with each supplier (JOD)' }, legend: { position: 'bottom' } } }
  })
})
</script>

<style scoped>
.card { @apply bg-white rounded-xl border border-gray-200 shadow-sm p-6; }
.title { @apply text-xl font-bold text-gray-900 mb-1; }
.sub { @apply text-sm text-gray-600 mb-4; }
.thead { @apply text-gray-700 border-b-2 border-gray-200; }
.th { @apply px-3 py-2 text-left font-semibold whitespace-nowrap align-bottom; }
.unit { @apply text-xs font-normal text-gray-500; }
.td { @apply px-3 py-3 align-top; }
</style>
