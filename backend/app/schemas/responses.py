from pydantic import BaseModel
from typing import List, Dict, Optional, Any


class RunCreateResponse(BaseModel):
    run_id: str
    summary: Dict[str, Any]


class SupplierSelection(BaseModel):
    resource_id: str
    supplier_id: str
    selected: int


class Flow(BaseModel):
    project_id: str
    resource_id: str
    supplier_id: str
    period_id: str
    quantity: float


class KPIs(BaseModel):
    total_cost: float
    total_env: float
    total_quality: float
    total_social: float
    avg_quality: float
    avg_social: float


class ConstraintSummary(BaseModel):
    budget_used: Optional[float] = None
    budget_cap: Optional[float] = None
    env_used: float
    env_cap: Optional[float] = None
    avg_quality: float
    q_min: Optional[float] = None
    avg_social: float
    s_min: Optional[float] = None
    suppliers_per_resource: Optional[Dict[str, int]] = None
    k_default: Optional[int] = None


class SolveResponse(BaseModel):
    status: str
    objective_mode: str
    objective_value: Optional[float] = None
    kpis: Optional[KPIs] = None
    selected_suppliers: Optional[List[SupplierSelection]] = None
    flows: Optional[List[Flow]] = None
    constraint_summary: Optional[ConstraintSummary] = None
    error_message: Optional[str] = None
    suggestions: Optional[List[str]] = None
