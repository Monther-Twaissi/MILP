from pyomo.environ import SolverFactory, TerminationCondition, value
from pyomo.opt import SolverStatus
from typing import Dict, Any, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class MILPSolver:
    def __init__(self, solver_name: str = 'cbc'):
        self.solver_name = solver_name
        self.solver = None
        
    def solve(self, model) -> Tuple[str, Optional[float], Optional[str]]:
        try:
            self.solver = SolverFactory(self.solver_name)
            
            if self.solver is None:
                return 'error', None, f"Solver '{self.solver_name}' not available. Please install it."
            
            results = self.solver.solve(model, tee=False)
            
            if results.solver.status == SolverStatus.ok:
                if results.solver.termination_condition == TerminationCondition.optimal:
                    obj_value = value(model.objective)
                    return 'optimal', obj_value, None
                elif results.solver.termination_condition == TerminationCondition.infeasible:
                    return 'infeasible', None, "Model is infeasible. Check constraints."
                else:
                    return 'error', None, f"Solver terminated with condition: {results.solver.termination_condition}"
            else:
                return 'error', None, f"Solver status: {results.solver.status}"
                
        except Exception as e:
            logger.error(f"Solver error: {str(e)}")
            return 'error', None, str(e)
    
    def extract_solution(self, model, data: Dict[str, Any]) -> Dict[str, Any]:
        selected_suppliers = []
        flows = []
        
        for r in model.R:
            for s in model.S:
                if (r, s) in model.RS:
                    y_val = value(model.y[r, s])
                    if y_val is not None and y_val > 0.5:
                        selected_suppliers.append({
                            'resource_id': r,
                            'supplier_id': s,
                            'selected': 1
                        })
        
        for i in model.I:
            for r in model.R:
                for s in model.S:
                    for t in model.T:
                        if (i, r, t) in model.IRT and (r, s, t) in model.RST:
                            x_val = value(model.x[i, r, s, t])
                            if x_val is not None and x_val > 1e-6:
                                flows.append({
                                    'project_id': i,
                                    'resource_id': r,
                                    'supplier_id': s,
                                    'period_id': t,
                                    'quantity': round(x_val, 4)
                                })
        
        return {
            'selected_suppliers': selected_suppliers,
            'flows': flows
        }
    
    def generate_infeasibility_suggestions(self, config: Dict[str, Any], data: Dict[str, Any]) -> List[str]:
        suggestions = []
        
        total_demand = sum(d['demand_qty'] for d in data['demand'])
        total_capacity = sum(s['capacity_qty'] for s in data['supply'])
        
        if total_capacity < total_demand:
            suggestions.append(f"Total capacity ({total_capacity}) is less than total demand ({total_demand}). Increase supplier capacities.")
        
        if config.get('e_max') is not None:
            suggestions.append(f"Environmental cap (E_max={config['e_max']}) may be too strict. Try increasing it.")
        
        if config.get('q_min') is not None:
            suggestions.append(f"Minimum quality constraint (Q_min={config['q_min']}) may be too high. Try lowering it.")
        
        if config.get('s_min') is not None:
            suggestions.append(f"Minimum social constraint (S_min={config['s_min']}) may be too high. Try lowering it.")
        
        if config.get('budget') is not None:
            min_cost = sum(
                min([s['unit_cost'] for s in data['supply'] 
                     if s['resource_id'] == d['resource_id'] and s['period_id'] == d['period_id']], 
                    default=float('inf')) * d['demand_qty']
                for d in data['demand']
            )
            if min_cost > config['budget']:
                suggestions.append(f"Budget ({config['budget']}) is insufficient. Minimum cost is approximately {min_cost:.2f}.")
        
        if config.get('k_default') is not None:
            suggestions.append(f"Supplier count limit (K={config['k_default']}) may be too restrictive. Try increasing it.")
        
        if not suggestions:
            suggestions.append("The model is infeasible. Review all constraints and data for inconsistencies.")
        
        return suggestions
