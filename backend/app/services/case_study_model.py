from typing import Any, Dict, List, Optional, Tuple

from pyomo.environ import (
    Binary, ConcreteModel, Constraint, NonNegativeReals, Objective, Set, SolverFactory,
    TerminationCondition, Var, minimize, value,
)
from pyomo.opt import SolverStatus

from app.services.case_study_io import planning_weeks

# Baseline values stated in the thesis report (Sections 3.5, 4.7, 4.9 / Table 4.6, scenario S0).
DEFAULT_WEIGHTS = {'wC': 0.40, 'wE': 0.25, 'wQ': 0.20, 'wS': 0.15}
REPORT_C_REF = 1_100_000.0
REPORT_E_REF = 1_100_000.0
REPORT_E_MAX = 2_050_000.0


def default_config() -> Dict[str, Any]:
    return {
        'weights': dict(DEFAULT_WEIGHTS),
        'cost_reference': REPORT_C_REF,
        'emission_reference': REPORT_E_REF,
        'e_max': REPORT_E_MAX,
        'rho_local': None,
        'enforce_lead_time': True,
        'price_adjustments': {},
        'solver': 'highs',
    }


class CaseStudyOptimizer:
    """MO-MILP of the thesis report, Chapter 3 (Eqs. 3.1-3.16).

    Decision variables (Eq. 3.16)
      x[i,r,s,t] >= 0  quantity of resource r delivered by supplier s to project i in week t
      y[r,s]   in {0,1} supplier s is activated for resource r
    """

    def __init__(self, data: Dict[str, Any], config: Optional[Dict[str, Any]] = None):
        self.data = data
        self.cfg = default_config()
        for k, v in (config or {}).items():
            if v is not None and k in self.cfg:
                self.cfg[k] = v
        self.weights = {**DEFAULT_WEIGHTS, **(self.cfg.get('weights') or {})}
        total_w = sum(float(self.weights[w]) for w in ('wC', 'wE', 'wQ', 'wS'))
        if abs(total_w - 1.0) > 1e-6:
            raise ValueError(f'Weights must sum to 1 (wC + wE + wQ + wS = 1); got {total_w:g}')
        for key in ('cost_reference', 'emission_reference'):
            if float(self.cfg[key]) <= 0:
                raise ValueError(f'{key} must be greater than 0')
        self.projects = {p['Project_Identifier']: p for p in data['projects']}
        self.resources = {r['Resource_Identifier']: r for r in data['resources']}
        self.suppliers = {s['Supplier_Identifier']: s for s in data['suppliers']}
        self.offers = {(o['Resource_Identifier'], o['Supplier_Identifier']): o for o in data['resource_suppliers']}
        self.weeks = planning_weeks(data)
        self.has_transit = bool(data.get('transit_columns'))
        self.demand_total = {}
        self.demand_week = {}
        for d in data['demand']:
            key = (d['Project_Identifier'], d['Resource_Identifier'])
            total = float(d['Calibrated_Total_Demand_Units'])
            self.demand_total[key] = total
            weekly = d.get('Weekly_Demand_20_Weeks_Units')
            self.demand_week[key] = float(weekly) if weekly else total / self.weeks
        self.arcs: Dict[Tuple[str, str, str], Dict[str, Any]] = {}
        self.excluded: List[Dict[str, Any]] = []

    def _lam(self, r):
        lam = self.resources[r].get('Unit_Weight_Lambda')
        return 1.0 if lam is None else float(lam)

    def _rho(self, i):
        override = self.cfg.get('rho_local')
        if override is not None:
            return float(override)
        return float(self.projects[i].get('Local_Sourcing_Minimum_Share') or 0)

    def _cap20(self, r, s):
        return float(self.offers[(r, s)]['Weekly_Supply_Capacity_Units']) * self.weeks

    def build_arcs(self):
        """Eq. 3.12: x = 0 if dist > dist_max,r or LT > LT_max,r, plus the 90-minute concrete transit rule."""
        adj = self.cfg.get('price_adjustments') or {}
        for (r, s), o in self.offers.items():
            res, sup = self.resources[r], self.suppliers[s]
            for i, prj in self.projects.items():
                if (i, r) not in self.demand_total:
                    continue
                dist = float(sup['distances_km'][i])
                transit = float(sup['transit_min'][i]) if self.has_transit else None
                reasons = []
                if dist > float(res['Maximum_Haul_Distance_Kilometers']):
                    reasons.append(f"distance {dist:g} km > max haul {res['Maximum_Haul_Distance_Kilometers']:g} km")
                limit = float(res.get('Maximum_Concrete_Transit_Minutes') or 0)
                if transit is not None and limit > 0 and transit > limit:
                    reasons.append(f"transit {transit:g} min > max {limit:g} min")
                if self.cfg['enforce_lead_time'] and float(sup['Lead_Time_Days']) > float(res['Maximum_Lead_Time_Days']):
                    reasons.append(f"lead time {sup['Lead_Time_Days']:g} d > max {res['Maximum_Lead_Time_Days']:g} d")
                if reasons:
                    self.excluded.append({'project_id': i, 'resource_id': r, 'supplier_id': s,
                                          'resource_name': res['Resource_Full_Name'],
                                          'supplier_name': sup['Supplier_Full_Name'],
                                          'reason': '; '.join(reasons)})
                    continue
                base = float(o['Base_Material_Price_JOD']) * (1 + float(adj.get(r, 0)) / 100.0)
                transport = float(o['Transport_Cost_Per_Unit_Per_Km_JOD']) * dist
                self.arcs[(i, r, s)] = {
                    'base': base,
                    'transport': transport,
                    'delivered': base + transport,
                    'emission': float(o['Emission_Factor_Kg_CO2e_Per_Unit']),
                    'quality': float(sup['Quality_Index_Score']),
                    'social': float(sup['Social_Safety_Index_Score']),
                    'local': sup['Service_Region_Name'] == prj['Service_Region_Name'],
                    'distance_km': dist,
                    'transit_min': transit,
                }

    def references(self):
        lam_demand = sum(self._lam(r) * self.demand_week[(i, r)] * self.weeks for (i, r) in self.demand_total)
        return float(self.cfg['cost_reference']), float(self.cfg['emission_reference']), float(lam_demand)

    def fixed_total(self):
        return sum(float(p['Fixed_Compliance_Cost_Jordanian_Dinars']) for p in self.projects.values())

    def precheck(self) -> List[str]:
        issues = []
        for (i, r), d in self.demand_total.items():
            if d > 0 and not any(a[0] == i and a[1] == r for a in self.arcs):
                issues.append(f'No feasible supplier for {r} at {i} after distance/transit/lead-time filters.')
        return issues

    def build(self) -> ConcreteModel:
        """Builds Eqs. 3.7-3.16.

        The workbook gives one weekly demand per project/resource (d_i,r,t is the same every week), so the
        weekly model is solved in its exactly equivalent aggregated form: X[i,r,s] = sum_t x[i,r,s,t] and
        x[i,r,s,t] = X[i,r,s] / |T|. Every weekly constraint (3.7, 3.11) holds for each t under this split, and
        the summed constraints (3.8, 3.10, 3.13-3.15) and the objective are unchanged.
        """
        self.build_arcs()
        m = ConcreteModel()
        A = list(self.arcs)
        T = list(range(1, self.weeks + 1))
        RS = sorted({(r, s) for (_, r, s) in A})
        m.A = Set(initialize=A, dimen=3)
        m.T = Set(initialize=T)
        m.RS = Set(initialize=RS, dimen=2)
        m.x = Var(m.A, domain=NonNegativeReals)
        m.y = Var(m.RS, domain=Binary)
        arc = self.arcs
        nT = len(T)

        def arcs_ir(i, r):
            return [a for a in A if a[0] == i and a[1] == r]

        def proj_arcs(i):
            return [a for a in A if a[0] == i]

        def d_h(i, r):
            return self.demand_week[(i, r)] * nT

        # (3.7) periodic demand satisfaction (JIT): sum_s x[i,r,s,t] = d[i,r,t] for every week t
        def demand_rule(m, i, r):
            arcs = arcs_ir(i, r)
            if not arcs:
                return Constraint.Skip
            return sum(m.x[a] for a in arcs) == d_h(i, r)
        m.demand = Constraint(list(self.demand_total), rule=lambda m, i, r: demand_rule(m, i, r))

        # (3.8) supplier capacity linking, Cap_20w = weeks x weekly capacity (Section 4.3, Table 4.5)
        def capacity_rule(m, r, s):
            return sum(m.x[a] for a in A if a[1] == r and a[2] == s) <= self._cap20(r, s) * m.y[r, s]
        m.capacity = Constraint(m.RS, rule=capacity_rule)

        # (3.9) maximum active suppliers per material
        def max_suppliers_rule(m, r):
            pairs = [(rr, s) for (rr, s) in RS if rr == r]
            if not pairs:
                return Constraint.Skip
            return sum(m.y[p] for p in pairs) <= int(self.resources[r]['Maximum_Suppliers_Allowed'])
        m.max_suppliers = Constraint(list(self.resources), rule=max_suppliers_rule)

        # (3.10) project budget ceiling
        def budget_rule(m, i):
            p = self.projects[i]
            return (sum(arc[a]['delivered'] * m.x[a] for a in proj_arcs(i))
                    + float(p['Fixed_Compliance_Cost_Jordanian_Dinars'])
                    <= float(p['Budget_Ceiling_Jordanian_Dinars']))
        m.budget = Constraint(list(self.projects), rule=budget_rule)

        # (3.11) conditional regional sourcing floor, for every i, r, t where local supply exists
        def local_rule(m, i, r):
            local = [a for a in arcs_ir(i, r) if arc[a]['local']]
            rho = self._rho(i)
            if not local or rho <= 0:
                return Constraint.Skip
            return sum(m.x[a] for a in local) >= rho * d_h(i, r)
        m.local_share = Constraint(list(self.demand_total), rule=lambda m, i, r: local_rule(m, i, r))

        # (3.13) / (3.14) project quality and safety/social floors
        def floor_rule(attr, col):
            def rule(m, i):
                floor = self.projects[i].get(col)
                if floor is None:
                    return Constraint.Skip
                lam_d = sum(self._lam(r) * d_h(ii, r) for (ii, r) in self.demand_total if ii == i)
                return sum(self._lam(a[1]) * arc[a][attr] * m.x[a] for a in proj_arcs(i)) >= float(floor) * lam_d
            return rule
        m.quality_floor = Constraint(list(self.projects), rule=floor_rule('quality', 'Quality_Minimum_Floor'))
        m.social_floor = Constraint(list(self.projects), rule=floor_rule('social', 'Social_Safety_Minimum_Floor'))

        # (3.15) network carbon emissions cap
        emis = sum(arc[a]['emission'] * m.x[a] for a in A)
        m.emission_cap = Constraint(expr=emis <= float(self.cfg['e_max']))

        # (3.1)-(3.5) unified weighted objective; by (3.7) the Q and S denominators equal sum(lambda * d)
        c_ref, e_ref, lam_d = self.references()
        w = self.weights
        cost = sum(arc[a]['delivered'] * m.x[a] for a in A) + self.fixed_total()
        qual = sum(self._lam(a[1]) * arc[a]['quality'] * m.x[a] for a in A) / lam_d
        soc = sum(self._lam(a[1]) * arc[a]['social'] * m.x[a] for a in A) / lam_d
        m.objective = Objective(
            expr=w['wC'] * cost / c_ref + w['wE'] * emis / e_ref + w['wQ'] * (1 - qual) + w['wS'] * (1 - soc),
            sense=minimize)
        self.model = m
        return m

    def solve(self) -> Dict[str, Any]:
        m = self.build()
        base = {
            'format': 'case_study',
            'objective_mode': 'weighted',
            'settings': self._settings(),
            'feasible_arcs': len(self.arcs),
            'excluded_arcs': self.excluded,
        }
        issues = self.precheck()
        if issues:
            return {**base, 'status': 'infeasible',
                    'error_message': 'Some demands have no feasible supplier.', 'suggestions': issues}
        name = (self.cfg.get('solver') or 'highs').lower()
        if name in ('highs', 'appsi_highs'):
            # HiGHS is the engine behind scipy.optimize.milp, the solver used in the report (Section 5.1)
            solver = SolverFactory('appsi_highs')
            if solver.available(exception_flag=False):
                solver.config.mip_gap = 0.0
        else:
            solver = SolverFactory(name)
            if name == 'cbc':
                solver.options.update({'ratio': 0, 'allow': 0})
        if solver is None or not solver.available(exception_flag=False):
            return {**base, 'status': 'error', 'error_message': f"Solver '{name}' is not available."}
        res = solver.solve(m, load_solutions=False)
        tc = res.solver.termination_condition
        if tc in (TerminationCondition.infeasible, TerminationCondition.infeasibleOrUnbounded):
            return {**base, 'status': 'infeasible', 'error_message': 'Model is infeasible.',
                    'suggestions': self._suggestions()}
        if res.solver.status != SolverStatus.ok or tc != TerminationCondition.optimal:
            return {**base, 'status': 'error', 'error_message': f'Solver ended with {res.solver.status} / {tc}'}
        m.solutions.load_from(res)
        return {**base, 'status': 'optimal', 'objective_value': value(m.objective), **self._results()}

    def _settings(self):
        c_ref, e_ref, _ = self.references()
        return {**{k: v for k, v in self.cfg.items() if k != 'weights'}, 'weights': self.weights,
                'cost_reference_used': round(c_ref, 2), 'emission_reference_used': round(e_ref, 2),
                'planning_weeks': self.weeks, 'transit_times_available': self.has_transit}

    def _suggestions(self):
        out = []
        min_e = sum(d * min((a['emission'] for k, a in self.arcs.items() if k[0] == i and k[1] == r), default=0)
                    for (i, r), d in self.demand_total.items())
        out.append(f"Emissions cap {self.cfg['e_max']:,.0f} kg CO2e vs minimum achievable "
                       f"~{min_e:,.0f} kg CO2e with current suppliers.")
        if self.cfg['enforce_lead_time']:
            out.append('Lead-time rule of Eq. 3.12 is on; it removes suppliers whose lead time exceeds the resource maximum.')
        out.append('Check project budgets, quality/safety floors and local sourcing shares.')
        return out

    def _results(self) -> Dict[str, Any]:
        m = self.model
        T = list(m.T)
        flows = []
        tot = {'base': 0.0, 'transport': 0.0, 'emission': 0.0, 'q': 0.0, 's': 0.0,
               'lam': 0.0, 'units': 0.0, 'local': 0.0}
        per_proj = {i: {'base': 0.0, 'transport': 0.0, 'emission': 0.0, 'q': 0.0, 's': 0.0,
                        'lam': 0.0, 'units': 0.0, 'local': 0.0} for i in self.projects}
        for a, info in self.arcs.items():
            qty = value(m.x[a]) or 0.0
            if qty <= 1e-6:
                continue
            i, r, s = a
            lam = self._lam(r)
            for agg in (tot, per_proj[i]):
                agg['base'] += qty * info['base']
                agg['transport'] += qty * info['transport']
                agg['emission'] += qty * info['emission']
                agg['q'] += lam * qty * info['quality']
                agg['s'] += lam * qty * info['social']
                agg['lam'] += lam * qty
                agg['units'] += qty
                agg['local'] += qty if info['local'] else 0.0
            flows.append({
                'project_id': i, 'resource_id': r, 'supplier_id': s,
                'resource_name': self.resources[r]['Resource_Full_Name'],
                'unit': self.resources[r]['Measurement_Unit_Full'],
                'supplier_name': self.suppliers[s]['Supplier_Full_Name'],
                'quantity': round(qty, 4),
                'weekly_quantity': round(qty / len(T), 4),
                'share_of_demand': round(qty / self.demand_total[(i, r)], 4) if self.demand_total[(i, r)] else 0,
                'distance_km': info['distance_km'],
                'transit_min': info['transit_min'],
                'unit_base_price': round(info['base'], 4),
                'unit_transport_cost': round(info['transport'], 4),
                'unit_delivered_cost': round(info['delivered'], 4),
                'total_cost': round(qty * info['delivered'], 2),
                'emissions_kg': round(qty * info['emission'], 2),
                'local': info['local'],
                'period_id': f'W1-W{len(T)}',
            })
        fixed_total = self.fixed_total()
        c_ref, e_ref, _ = self.references()
        w = self.weights

        def avg(agg, k):
            return agg[k] / agg['lam'] if agg['lam'] else 0.0

        total_cost = tot['base'] + tot['transport'] + fixed_total
        q_val, s_val = avg(tot, 'q'), avg(tot, 's')
        total_budget = sum(float(p['Budget_Ceiling_Jordanian_Dinars']) for p in self.projects.values())
        kpis = {
            'total_cost': round(total_cost, 2),
            'material_cost': round(tot['base'], 2),
            'transport_cost': round(tot['transport'], 2),
            'fixed_compliance_cost': round(fixed_total, 2),
            'total_budget': round(total_budget, 2),
            'budget_utilization': round(total_cost / total_budget, 4) if total_budget else None,
            'total_env': round(tot['emission'], 2),
            'avg_quality': round(q_val, 4),
            'avg_social': round(s_val, 4),
            'local_share': round(tot['local'] / tot['units'], 4) if tot['units'] else 0,
            'total_units': round(tot['units'], 2),
            'cost_index': round(total_cost / c_ref, 4),
            'emission_index': round(tot['emission'] / e_ref, 4),
            'objective_terms': {
                'cost': round(w['wC'] * total_cost / c_ref, 4),
                'emissions': round(w['wE'] * tot['emission'] / e_ref, 4),
                'quality': round(w['wQ'] * (1 - q_val), 4),
                'social': round(w['wS'] * (1 - s_val), 4),
            },
        }
        projects = []
        for i, p in self.projects.items():
            agg = per_proj[i]
            fixed = float(p['Fixed_Compliance_Cost_Jordanian_Dinars'])
            budget = float(p['Budget_Ceiling_Jordanian_Dinars'])
            total = agg['base'] + agg['transport'] + fixed
            projects.append({
                'project_id': i, 'project_name': p['Project_Full_Name'], 'region': p['Service_Region_Name'],
                'material_cost': round(agg['base'], 2), 'transport_cost': round(agg['transport'], 2),
                'fixed_compliance_cost': round(fixed, 2), 'total_cost': round(total, 2),
                'budget': budget, 'budget_utilization': round(total / budget, 4) if budget else None,
                'emissions_kg': round(agg['emission'], 2),
                'quality': round(avg(agg, 'q'), 4), 'quality_floor': p.get('Quality_Minimum_Floor'),
                'social': round(avg(agg, 's'), 4), 'social_floor': p.get('Social_Safety_Minimum_Floor'),
                'local_share': round(agg['local'] / agg['units'], 4) if agg['units'] else 0,
                'local_share_floor': self._rho(i),
            })
        selected = []
        for (r, s) in m.RS:
            used = sum(f['quantity'] for f in flows if f['resource_id'] == r and f['supplier_id'] == s)
            if (value(m.y[r, s]) or 0) > 0.5 and used > 1e-6:
                cap = self._cap20(r, s)
                selected.append({'resource_id': r, 'supplier_id': s, 'selected': 1,
                                 'resource_name': self.resources[r]['Resource_Full_Name'],
                                 'supplier_name': self.suppliers[s]['Supplier_Full_Name'],
                                 'quantity': round(used, 4), 'capacity': cap,
                                 'capacity_utilization': round(used / cap, 4) if cap else None})
        suppliers_per_resource = {r: sum(1 for x in selected if x['resource_id'] == r) for r in self.resources}
        return {
            'kpis': kpis,
            'projects': projects,
            'selected_suppliers': selected,
            'flows': flows,
            'constraint_summary': {
                'env_used': kpis['total_env'], 'env_cap': self.cfg.get('e_max'),
                'avg_quality': kpis['avg_quality'], 'avg_social': kpis['avg_social'],
                'suppliers_per_resource': suppliers_per_resource,
                'max_suppliers_per_resource': {r: int(v['Maximum_Suppliers_Allowed']) for r, v in self.resources.items()},
            },
        }
