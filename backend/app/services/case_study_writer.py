import pandas as pd


def write_case_study_results(path: str, result: dict):
    k = result['kpis']
    s = result['settings']
    z = k['objective_terms']
    summary = [
        ('Status', result['status']),
        ('Objective value Z (Eq. 3.1)', result.get('objective_value')),
        ('  wC * C / C_ref', z['cost']),
        ('  wE * E / E_ref', z['emissions']),
        ('  wQ * (1 - Q)', z['quality']),
        ('  wS * (1 - S)', z['social']),
        ('Total cost C incl. compliance RC (JOD)', k['total_cost']),
        ('Base material cost (JOD)', k['material_cost']),
        ('Transport cost (JOD)', k['transport_cost']),
        ('Fixed compliance cost RC (JOD)', k['fixed_compliance_cost']),
        ('Combined budget (JOD)', k['total_budget']),
        ('Budget utilisation', k['budget_utilization']),
        ('Emissions E (kg CO2e)', k['total_env']),
        ('Quality Q (Eq. 3.4)', k['avg_quality']),
        ('Safety/social S (Eq. 3.5)', k['avg_social']),
        ('Regional local sourcing share', k['local_share']),
        ('Feasible delivery arcs', result['feasible_arcs']),
        ('Excluded arcs', len(result['excluded_arcs'])),
        ('', ''),
        ('Weights wC / wE / wQ / wS', ' / '.join(str(s['weights'][w]) for w in ('wC', 'wE', 'wQ', 'wS'))),
        ('C_ref (JOD)', s['cost_reference_used']),
        ('E_ref (kg CO2e)', s['emission_reference_used']),
        ('E_max (kg CO2e)', s.get('e_max')),
        ('rho_local', s.get('rho_local') if s.get('rho_local') is not None else 'Local_Sourcing_Minimum_Share per project'),
        ('Lead-time rule (Eq. 3.12)', s['enforce_lead_time']),
        ('Transit times in workbook', s.get('transit_times_available')),
        ('Planning weeks', s['planning_weeks']),
        ('Price changes (%)', str(s.get('price_adjustments') or {})),
    ]
    with pd.ExcelWriter(path, engine='openpyxl') as w:
        pd.DataFrame(summary, columns=['Metric', 'Value']).to_excel(w, sheet_name='Summary', index=False)
        pd.DataFrame(result['projects']).to_excel(w, sheet_name='ByProject', index=False)
        pd.DataFrame(result['selected_suppliers']).to_excel(w, sheet_name='SelectedSuppliers', index=False)
        pd.DataFrame(result['flows']).to_excel(w, sheet_name='Allocations', index=False)
        if result['excluded_arcs']:
            pd.DataFrame(result['excluded_arcs']).to_excel(w, sheet_name='ExcludedRoutes', index=False)
