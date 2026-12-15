from typing import Dict, Any, List
from pyomo.environ import value


class MetricsCalculator:
    def __init__(self, model, data: Dict[str, Any], config: Dict[str, Any]):
        self.model = model
        self.data = data
        self.config = config
    
    def calculate_kpis(self) -> Dict[str, float]:
        m = self.model
        
        total_cost = sum(
            value(m.unit_cost[r, s, t]) * value(m.x[i, r, s, t])
            for i in m.I for r in m.R for s in m.S for t in m.T
            if (i, r, t) in m.IRT and (r, s, t) in m.RST
        )
        
        total_env = sum(
            value(m.env_e[r, s]) * value(m.x[i, r, s, t])
            for i in m.I for r in m.R for s in m.S for t in m.T
            if (i, r, t) in m.IRT and (r, s, t) in m.RST and (r, s) in m.RS
        )
        
        total_quality = sum(
            value(m.quality_q[r, s]) * value(m.x[i, r, s, t])
            for i in m.I for r in m.R for s in m.S for t in m.T
            if (i, r, t) in m.IRT and (r, s, t) in m.RST and (r, s) in m.RS
        )
        
        total_social = sum(
            value(m.social_s[r, s]) * value(m.x[i, r, s, t])
            for i in m.I for r in m.R for s in m.S for t in m.T
            if (i, r, t) in m.IRT and (r, s, t) in m.RST and (r, s) in m.RS
        )
        
        total_quantity = sum(
            value(m.x[i, r, s, t])
            for i in m.I for r in m.R for s in m.S for t in m.T
            if (i, r, t) in m.IRT and (r, s, t) in m.RST
        )
        
        avg_quality = total_quality / total_quantity if total_quantity > 0 else 0
        avg_social = total_social / total_quantity if total_quantity > 0 else 0
        
        return {
            'total_cost': round(total_cost, 2),
            'total_env': round(total_env, 2),
            'total_quality': round(total_quality, 2),
            'total_social': round(total_social, 2),
            'avg_quality': round(avg_quality, 4),
            'avg_social': round(avg_social, 4)
        }
    
    def calculate_constraint_summary(self) -> Dict[str, Any]:
        m = self.model
        
        summary = {}
        
        if self.config.get('budget') is not None:
            total_cost = sum(
                value(m.unit_cost[r, s, t]) * value(m.x[i, r, s, t])
                for i in m.I for r in m.R for s in m.S for t in m.T
                if (i, r, t) in m.IRT and (r, s, t) in m.RST
            )
            summary['budget_used'] = round(total_cost, 2)
            summary['budget_cap'] = self.config['budget']
        
        total_env = sum(
            value(m.env_e[r, s]) * value(m.x[i, r, s, t])
            for i in m.I for r in m.R for s in m.S for t in m.T
            if (i, r, t) in m.IRT and (r, s, t) in m.RST and (r, s) in m.RS
        )
        summary['env_used'] = round(total_env, 2)
        
        if self.config.get('e_max') is not None:
            summary['env_cap'] = self.config['e_max']
        
        total_quantity = sum(
            value(m.x[i, r, s, t])
            for i in m.I for r in m.R for s in m.S for t in m.T
            if (i, r, t) in m.IRT and (r, s, t) in m.RST
        )
        
        if total_quantity > 0:
            total_quality = sum(
                value(m.quality_q[r, s]) * value(m.x[i, r, s, t])
                for i in m.I for r in m.R for s in m.S for t in m.T
                if (i, r, t) in m.IRT and (r, s, t) in m.RST and (r, s) in m.RS
            )
            summary['avg_quality'] = round(total_quality / total_quantity, 4)
            
            total_social = sum(
                value(m.social_s[r, s]) * value(m.x[i, r, s, t])
                for i in m.I for r in m.R for s in m.S for t in m.T
                if (i, r, t) in m.IRT and (r, s, t) in m.RST and (r, s) in m.RS
            )
            summary['avg_social'] = round(total_social / total_quantity, 4)
        else:
            summary['avg_quality'] = 0
            summary['avg_social'] = 0
        
        if self.config.get('q_min') is not None:
            summary['q_min'] = self.config['q_min']
        
        if self.config.get('s_min') is not None:
            summary['s_min'] = self.config['s_min']
        
        if self.config.get('k_default') is not None:
            suppliers_per_resource = {}
            for r in m.R:
                count = sum(1 for s in m.S if (r, s) in m.RS and value(m.y[r, s]) > 0.5)
                suppliers_per_resource[r] = count
            summary['suppliers_per_resource'] = suppliers_per_resource
            summary['k_default'] = self.config['k_default']
        
        return summary
