from pyomo.environ import (
    ConcreteModel, Set, Var, Param, Objective, Constraint,
    NonNegativeReals, Binary, minimize, maximize, value
)
from typing import Dict, Any, Optional


class MILPModelBuilder:
    def __init__(self, data: Dict[str, Any], config: Dict[str, Any]):
        self.data = data
        self.config = config
        self.model = ConcreteModel()
        
    def build(self) -> ConcreteModel:
        self._define_sets()
        self._define_parameters()
        self._define_variables()
        self._define_constraints()
        self._define_objective()
        
        return self.model
    
    def _define_sets(self):
        m = self.model
        
        m.I = Set(initialize=[p['project_id'] for p in self.data['projects']])
        m.R = Set(initialize=[r['resource_id'] for r in self.data['resources']])
        m.S = Set(initialize=[s['supplier_id'] for s in self.data['suppliers']])
        m.T = Set(initialize=[t['period_id'] for t in self.data['periods']])
        
        demand_tuples = [
            (d['project_id'], d['resource_id'], d['period_id'])
            for d in self.data['demand']
        ]
        m.IRT = Set(initialize=demand_tuples, dimen=3)
        
        supply_tuples = [
            (s['resource_id'], s['supplier_id'], s['period_id'])
            for s in self.data['supply']
        ]
        m.RST = Set(initialize=supply_tuples, dimen=3)
    
    def _define_parameters(self):
        m = self.model
        
        demand_dict = {
            (d['project_id'], d['resource_id'], d['period_id']): d['demand_qty']
            for d in self.data['demand']
        }
        m.demand = Param(m.IRT, initialize=demand_dict, default=0)
        
        capacity_dict = {
            (s['resource_id'], s['supplier_id'], s['period_id']): s['capacity_qty']
            for s in self.data['supply']
        }
        m.capacity = Param(m.RST, initialize=capacity_dict, default=0)
        
        cost_dict = {
            (s['resource_id'], s['supplier_id'], s['period_id']): s['unit_cost']
            for s in self.data['supply']
        }
        m.unit_cost = Param(m.RST, initialize=cost_dict, default=0)
        
        quality_dict = {}
        env_dict = {}
        social_dict = {}
        
        for s in self.data['supply']:
            key = (s['resource_id'], s['supplier_id'])
            quality_dict[key] = s['quality_q']
            env_dict[key] = s['env_e']
            social_dict[key] = s['social_s']
        
        rs_set = Set(initialize=list(quality_dict.keys()), dimen=2)
        m.RS = rs_set
        m.quality_q = Param(m.RS, initialize=quality_dict, default=0)
        m.env_e = Param(m.RS, initialize=env_dict, default=0)
        m.social_s = Param(m.RS, initialize=social_dict, default=0)
    
    def _define_variables(self):
        m = self.model
        
        def x_bounds(model, i, r, s, t):
            if (i, r, t) in model.IRT and (r, s, t) in model.RST:
                return (0, None)
            return (0, 0)
        
        m.x = Var(m.I, m.R, m.S, m.T, domain=NonNegativeReals, bounds=x_bounds)
        m.y = Var(m.R, m.S, domain=Binary)
    
    def _define_constraints(self):
        m = self.model
        
        def demand_satisfaction_rule(model, i, r, t):
            if (i, r, t) in model.IRT:
                valid_suppliers = [s for s in model.S if (r, s, t) in model.RST]
                if valid_suppliers:
                    return sum(model.x[i, r, s, t] for s in valid_suppliers) >= model.demand[i, r, t]
            return Constraint.Skip
        
        m.demand_satisfaction = Constraint(m.I, m.R, m.T, rule=demand_satisfaction_rule)
        
        def capacity_rule(model, r, s, t):
            if (r, s, t) in model.RST:
                valid_projects = [i for i in model.I if (i, r, t) in model.IRT]
                if valid_projects:
                    return sum(model.x[i, r, s, t] for i in valid_projects) <= model.capacity[r, s, t]
            return Constraint.Skip
        
        m.capacity_constraint = Constraint(m.R, m.S, m.T, rule=capacity_rule)
        
        def linking_rule(model, i, r, s, t):
            if (i, r, t) in model.IRT and (r, s, t) in model.RST:
                M = sum(model.demand[ii, r, tt] for ii in model.I for tt in model.T if (ii, r, tt) in model.IRT)
                if M > 0:
                    return model.x[i, r, s, t] <= M * model.y[r, s]
            return Constraint.Skip
        
        m.linking_constraint = Constraint(m.I, m.R, m.S, m.T, rule=linking_rule)
        
        k_default = self.config.get('k_default')
        if k_default is not None:
            def supplier_count_rule(model, r):
                return sum(model.y[r, s] for s in model.S if (r, s) in model.RS) <= k_default
            
            m.supplier_count = Constraint(m.R, rule=supplier_count_rule)
        
        budget = self.config.get('budget')
        if budget is not None:
            def budget_rule(model):
                return sum(
                    model.unit_cost[r, s, t] * model.x[i, r, s, t]
                    for i in model.I for r in model.R for s in model.S for t in model.T
                    if (i, r, t) in model.IRT and (r, s, t) in model.RST
                ) <= budget
            
            m.budget_constraint = Constraint(rule=budget_rule)
        
        e_max = self.config.get('e_max')
        if e_max is not None:
            def env_cap_rule(model):
                return sum(
                    model.env_e[r, s] * model.x[i, r, s, t]
                    for i in model.I for r in model.R for s in model.S for t in model.T
                    if (i, r, t) in model.IRT and (r, s, t) in model.RST and (r, s) in model.RS
                ) <= e_max
            
            m.env_cap_constraint = Constraint(rule=env_cap_rule)
        
        q_min = self.config.get('q_min')
        if q_min is not None:
            def quality_min_rule(model):
                total_quality = sum(
                    model.quality_q[r, s] * model.x[i, r, s, t]
                    for i in model.I for r in model.R for s in model.S for t in model.T
                    if (i, r, t) in model.IRT and (r, s, t) in model.RST and (r, s) in model.RS
                )
                total_quantity = sum(
                    model.x[i, r, s, t]
                    for i in model.I for r in model.R for s in model.S for t in model.T
                    if (i, r, t) in model.IRT and (r, s, t) in model.RST
                )
                return total_quality >= q_min * total_quantity
            
            m.quality_min_constraint = Constraint(rule=quality_min_rule)
        
        s_min = self.config.get('s_min')
        if s_min is not None:
            def social_min_rule(model):
                total_social = sum(
                    model.social_s[r, s] * model.x[i, r, s, t]
                    for i in model.I for r in model.R for s in model.S for t in model.T
                    if (i, r, t) in model.IRT and (r, s, t) in model.RST and (r, s) in model.RS
                )
                total_quantity = sum(
                    model.x[i, r, s, t]
                    for i in model.I for r in model.R for s in model.S for t in model.T
                    if (i, r, t) in model.IRT and (r, s, t) in model.RST
                )
                return total_social >= s_min * total_quantity
            
            m.social_min_constraint = Constraint(rule=social_min_rule)
    
    def _define_objective(self):
        m = self.model
        objective_mode = self.config.get('objective_mode', 'epsilon')
        
        if objective_mode == 'weighted':
            wC = self.config.get('wC', 1.0)
            wE = self.config.get('wE', 0.0)
            wQ = self.config.get('wQ', 0.0)
            wS = self.config.get('wS', 0.0)
            
            def weighted_obj_rule(model):
                total_cost = sum(
                    model.unit_cost[r, s, t] * model.x[i, r, s, t]
                    for i in model.I for r in model.R for s in model.S for t in model.T
                    if (i, r, t) in model.IRT and (r, s, t) in model.RST
                )
                total_env = sum(
                    model.env_e[r, s] * model.x[i, r, s, t]
                    for i in model.I for r in model.R for s in model.S for t in model.T
                    if (i, r, t) in model.IRT and (r, s, t) in model.RST and (r, s) in model.RS
                )
                total_quality = sum(
                    model.quality_q[r, s] * model.x[i, r, s, t]
                    for i in model.I for r in model.R for s in model.S for t in model.T
                    if (i, r, t) in model.IRT and (r, s, t) in model.RST and (r, s) in model.RS
                )
                total_social = sum(
                    model.social_s[r, s] * model.x[i, r, s, t]
                    for i in model.I for r in model.R for s in model.S for t in model.T
                    if (i, r, t) in model.IRT and (r, s, t) in model.RST and (r, s) in model.RS
                )
                return wC * total_cost + wE * total_env - wQ * total_quality - wS * total_social
            
            m.objective = Objective(rule=weighted_obj_rule, sense=minimize)
        else:
            def cost_obj_rule(model):
                return sum(
                    model.unit_cost[r, s, t] * model.x[i, r, s, t]
                    for i in model.I for r in model.R for s in model.S for t in model.T
                    if (i, r, t) in model.IRT and (r, s, t) in model.RST
                )
            
            m.objective = Objective(rule=cost_obj_rule, sense=minimize)
