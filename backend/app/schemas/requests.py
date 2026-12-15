from pydantic import BaseModel, Field
from typing import Optional, Dict


class SolveRequest(BaseModel):
    objective_mode: str = Field(default="epsilon", description="epsilon or weighted")
    weights: Optional[Dict[str, float]] = Field(default=None, description="wC, wE, wQ, wS for weighted mode")
    budget: Optional[float] = Field(default=None, description="Budget cap")
    e_max: Optional[float] = Field(default=None, description="Environmental cap")
    q_min: Optional[float] = Field(default=None, description="Minimum average quality")
    s_min: Optional[float] = Field(default=None, description="Minimum average social")
    k_default: Optional[int] = Field(default=None, description="Max suppliers per resource")
    solver: Optional[str] = Field(default="cbc", description="Solver to use: cbc, glpk, gurobi")
    # Case-study workbook options
    rho_local: Optional[float] = Field(default=None, description="Regional sourcing floor rho_local (Eq. 3.11) for all projects; default Local_Sourcing_Minimum_Share")
    enforce_lead_time: Optional[bool] = Field(default=None, description="Lead-time part of Eq. 3.12")
    cost_reference: Optional[float] = Field(default=None, description="Cost normalisation reference (JOD)")
    emission_reference: Optional[float] = Field(default=None, description="Emission normalisation reference (kg CO2e)")
    price_adjustments: Optional[Dict[str, float]] = Field(default=None, description="Percent price change per resource id")
