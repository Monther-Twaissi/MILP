// Default values are the baseline (S0) values stated in the thesis report (Sections 3.5, 4.7, Table 4.6).
export const defaultCaseStudyConfig = () => ({
  weights: { wC: 0.4, wE: 0.25, wQ: 0.2, wS: 0.15 },
  cost_reference: 1100000,
  emission_reference: 1100000,
  e_max: 2050000,
  rho_local: null,
  enforce_lead_time: true,
  price_adjustments: {},
  solver: 'highs'
})

const S0_WEIGHTS = { wC: 0.4, wE: 0.25, wQ: 0.2, wS: 0.15 }

// Table 4.6: Optimization Scenarios and Sensitivity Stress-Test Configurations
export const reportScenarios = [
  { id: 'S0', name: 'Baseline (Balanced)', weights: S0_WEIGHTS,
    change: 'Balanced weights: cost 0.40, emissions 0.25, quality 0.20, safety 0.15. 40% local floor, carbon cap 2,050,000 kg.' },
  { id: 'S1', name: 'High-Carbon-Focus', weights: { wC: 0.25, wE: 0.45, wQ: 0.15, wS: 0.15 },
    change: 'Emissions weight raised to 0.45, cost lowered to 0.25.' },
  { id: 'S2', name: 'Cost-Priority', weights: { wC: 0.6, wE: 0.15, wQ: 0.15, wS: 0.1 },
    change: 'Cost weight raised to 0.60.' },
  { id: 'S3', name: 'Quality & Safety Focus', weights: { wC: 0.25, wE: 0.15, wQ: 0.35, wS: 0.25 },
    change: 'Quality 0.35 and safety 0.25 weights raised.' },
  { id: 'S4', name: 'High Local Floor (50%)', weights: S0_WEIGHTS, rho_local: 0.5,
    change: 'At least 50% of each material must come from suppliers in the project region.' },
  { id: 'S5', name: 'Relaxed Local Floor (30%)', weights: S0_WEIGHTS, rho_local: 0.3,
    change: 'Local floor lowered to 30%.' },
  { id: 'P1', name: 'Moderate Price Shock', weights: S0_WEIGHTS, price_adjustments: { RES_02: 15, RES_01: 10 },
    change: 'Steel (RES_02) prices +15%, cement (RES_01) prices +10%.' },
  { id: 'P2', name: 'Severe Price Shock', weights: S0_WEIGHTS, price_adjustments: { RES_02: 25, RES_01: 20 },
    change: 'Steel (RES_02) prices +25%, cement (RES_01) prices +20%.' },
  { id: 'E1', name: 'Strict Carbon Cap Test', weights: S0_WEIGHTS, e_max: 1800000,
    change: 'Carbon cap lowered to 1,800,000 kg. The report shows no plan can meet it (infeasible).' }
]

export const scenarioConfig = (id, current) => {
  const sc = reportScenarios.find(s => s.id === id)
  const base = defaultCaseStudyConfig()
  return {
    ...base,
    enforce_lead_time: current?.enforce_lead_time ?? base.enforce_lead_time,
    solver: current?.solver ?? base.solver,
    weights: { ...sc.weights },
    rho_local: sc.rho_local ?? null,
    e_max: sc.e_max ?? base.e_max,
    price_adjustments: { ...(sc.price_adjustments || {}) }
  }
}

// Symbols of the thesis model (Chapter 3) and where each value comes from.
export const glossary = [
  { symbol: 'x_i,r,s,t', name: 'Delivered quantity', meaning: 'Units of material r that supplier s delivers to project i in week t. The optimizer chooses these.', source: 'Decision variable' },
  { symbol: 'y_r,s', name: 'Supplier activated', meaning: '1 if supplier s is used for material r, otherwise 0. The optimizer chooses these.', source: 'Decision variable' },
  { symbol: 'Z', name: 'Objective score', meaning: 'Weighted total of cost, emissions, lost quality and lost safety. Lower is better.', source: 'Eq. 3.1' },
  { symbol: 'C', name: 'Total cost (JOD)', meaning: 'Material price + transport cost + fixed compliance cost RC_i of all projects.', source: 'Eq. 3.2' },
  { symbol: 'c_i,r,s,t', name: 'Delivered unit cost (JOD)', meaning: 'Base_Material_Price_JOD + Transport_Cost_Per_Unit_Per_Km_JOD × distance to the project.', source: 'Offers + Suppliers sheets' },
  { symbol: 'RC_i', name: 'Fixed compliance cost (JOD)', meaning: 'Fixed regulatory cost of project i.', source: 'Fixed_Compliance_Cost_Jordanian_Dinars' },
  { symbol: 'E', name: 'Total emissions (kg CO2e)', meaning: 'Emission factor × delivered quantity, summed over all deliveries.', source: 'Eq. 3.3, Emission_Factor_Kg_CO2e_Per_Unit' },
  { symbol: 'Q', name: 'Portfolio quality (0–1)', meaning: 'Average supplier quality score, weighted by delivered units and λ_r.', source: 'Eq. 3.4, Quality_Index_Score' },
  { symbol: 'S', name: 'Portfolio safety / social (0–1)', meaning: 'Average supplier safety score, weighted by delivered units and λ_r.', source: 'Eq. 3.5, Social_Safety_Index_Score' },
  { symbol: 'λ_r', name: 'Unit weight', meaning: 'How much one unit of material r counts in the Q and S averages (1 in the report).', source: 'Unit_Weight_Lambda' },
  { symbol: 'ω_C, ω_E, ω_Q, ω_S', name: 'Objective weights', meaning: 'Importance of cost, emissions, quality and safety. Must add up to 1.', source: 'Table 4.6' },
  { symbol: 'C_ref, E_ref', name: 'Scaling references', meaning: 'Divide cost and emissions so all four terms of Z have no units.', source: 'Section 4.7 (1,100,000 each)' },
  { symbol: 'd_i,r,t', name: 'Weekly demand', meaning: 'Units of material r project i needs each week.', source: 'Weekly_Demand_20_Weeks_Units' },
  { symbol: 'Cap_r,s', name: 'Supplier capacity', meaning: '20 weeks × weekly capacity of supplier s for material r, shared by all projects.', source: 'Weekly_Supply_Capacity_Units' },
  { symbol: 'B_i', name: 'Project budget (JOD)', meaning: 'Maximum spend of project i, including RC_i.', source: 'Budget_Ceiling_Jordanian_Dinars' },
  { symbol: 'ρ_local', name: 'Local sourcing floor', meaning: 'Minimum share of each material that must come from suppliers in the project region L(i).', source: 'Eq. 3.11, Local_Sourcing_Minimum_Share' },
  { symbol: 'Q_min,i, S_min,i', name: 'Quality and safety floors', meaning: 'Minimum average quality and safety each project must reach.', source: 'Quality_Minimum_Floor, Social_Safety_Minimum_Floor' },
  { symbol: 'E_max', name: 'Carbon cap (kg CO2e)', meaning: 'Maximum total emissions of the whole network.', source: 'Eq. 3.15 (2,050,000)' }
]

export const pretty = (name) => (name || '').replaceAll('_', ' ')

export const fmt = (num, digits = 2) => {
  if (num === null || num === undefined) return '—'
  return new Intl.NumberFormat('en-US', { minimumFractionDigits: digits, maximumFractionDigits: digits }).format(num)
}

export const pct = (num, digits = 1) => (num === null || num === undefined ? '—' : `${(num * 100).toFixed(digits)}%`)
