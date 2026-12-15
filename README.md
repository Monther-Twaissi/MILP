# Sustainable Construction Supply Chain Optimizer

## Jordan case-study workbook

The app also accepts the five-sheet thesis workbook (`Jordan_Three_Projects_Case_Study_Projects.xlsx`). Sheets are detected by their columns, so their names do not matter:

| Role | Detected by | Columns used |
|---|---|---|
| Projects | `Budget_Ceiling_Jordanian_Dinars` | region, budget minus fixed compliance cost, quality/social floors, local sourcing share (floors, apartments and GFA are shown in the UI) |
| Resources | `Maximum_Haul_Distance_Kilometers` | unit weight λ, max suppliers, max haul distance, max lead time, max concrete transit minutes |
| Suppliers | `Quality_Index_Score` | region, `Distance_To_<project>_Km`, optional `Transit_To_<project>_Min` (Table 4.3 transit times), quality and social indices, lead time |
| Resource-supplier offers | `Base_Material_Price_JOD` | base price, transport cost per unit-km, emission factor, weekly capacity (Cap_20w = weeks x weekly) |
| Demand | `Calibrated_Total_Demand_Units` | total and weekly demand (planning horizon = total / weekly) |

The model (`backend/app/services/case_study_model.py`) implements exactly Eqs. 3.1-3.16 of the thesis report: the weighted objective Z, weekly demand (3.7), capacity linking (3.8), max suppliers (3.9), budgets (3.10), conditional regional floor (3.11), haul distance / 90-minute concrete transit / lead time (3.12), quality and safety floors (3.13-3.14) and the emissions cap (3.15). Defaults are the report's S0 values and the UI offers the Table 4.6 scenarios. With the lead-time rule off and the HiGHS solver (the engine of `scipy.optimize.milp` used in the report) it reproduces Tables 5.1-5.4. Install `highspy` (in `requirements.txt`).

A production-ready web application for optimizing sustainable construction supply-chain networks using Mixed Integer Linear Programming (MILP). The system handles multi-project, multi-resource, multi-supplier, and multi-period optimization scenarios.

## Features

- **Excel-based Input**: Upload structured Excel files with projects, resources, suppliers, demand, and supply data
- **Dual Optimization Methods**:
  - **Epsilon-Constraint** (default): Minimize cost while satisfying environmental, quality, and social constraints
  - **Weighted Single Objective**: Combine all objectives using custom weights
- **Multiple Solvers**: Support for CBC (default), GLPK, and Gurobi
- **Comprehensive Results**: JSON and Excel exports with KPIs, flows, and constraint summaries
- **Modern UI**: Built with Nuxt 3 and TailwindCSS for a responsive user experience

## Technology Stack

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **MILP Modeling**: Pyomo
- **Solvers**: CBC (default, open-source), GLPK, Gurobi (optional)
- **Excel I/O**: pandas + openpyxl
- **Testing**: pytest

### Frontend
- **Framework**: Nuxt 3 (JavaScript only, no TypeScript)
- **Styling**: TailwindCSS
- **State Management**: Vue 3 Composition API

## Project Structure

```
MILP/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py          # API endpoints
│   │   ├── services/
│   │   │   ├── excel_io.py        # Excel reading/writing
│   │   │   ├── validate.py        # Data validation
│   │   │   ├── model_builder.py   # MILP model construction
│   │   │   ├── solver.py          # Solver interface
│   │   │   └── metrics.py         # KPI calculations
│   │   ├── schemas/
│   │   │   ├── requests.py        # Request models
│   │   │   └── responses.py       # Response models
│   │   └── main.py                # FastAPI app
│   ├── tests/
│   │   ├── test_validation.py
│   │   └── test_small_instance.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── pages/
│   │   ├── index.vue              # Upload & configuration
│   │   └── results/[run_id].vue   # Results display
│   ├── components/
│   │   ├── UploadBox.vue
│   │   ├── ObjectiveSelector.vue
│   │   ├── WeightsForm.vue
│   │   ├── EpsilonForm.vue
│   │   └── ResultsTables.vue
│   ├── composables/
│   │   └── useApi.js              # API client
│   ├── nuxt.config.js
│   ├── package.json
│   └── Dockerfile
├── scripts/
│   └── generate_template.py       # Excel template generator
├── docker-compose.yml
└── README.md
```

## Installation & Setup

### Prerequisites

- Python 3.11+
- Node.js 20+
- CBC solver (for MILP optimization)

### Option 1: Docker Compose (Recommended)

1. Clone the repository
2. Run with Docker Compose:

```bash
docker-compose up --build
```

- Backend will be available at: http://localhost:8000
- Frontend will be available at: http://localhost:3000
- API docs at: http://localhost:8000/docs

### Option 2: Manual Setup

#### Backend Setup

1. Navigate to backend directory:

```bash
cd backend
```

2. Create virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Install CBC solver:

**Ubuntu/Debian:**
```bash
sudo apt-get install coinor-cbc
```

**macOS:**
```bash
brew install cbc
```

**Windows:**
Download from: https://github.com/coin-or/Cbc/releases

5. Create `.env` file (optional):

```bash
cp .env.example .env
```

6. Run the backend:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup

1. Navigate to frontend directory:

```bash
cd frontend
```

2. Install dependencies:

```bash
npm install
```

3. Run the development server:

```bash
npm run dev
```

Frontend will be available at: http://localhost:3000

## Usage

### 1. Generate Excel Template

Generate a sample Excel template with example data:

```bash
cd scripts
python generate_template.py template.xlsx
```

This creates a template with:
- 2 projects
- 2 resources (Concrete, Steel)
- 3 suppliers
- 3 time periods
- Sample demand and supply data
- Model configuration parameters

### 2. Excel File Structure

Your Excel file must contain these sheets:

#### Projects
| project_id | project_name | region |
|------------|--------------|--------|
| P1         | Building A   | North  |

#### Resources
| resource_id | resource_name | unit |
|-------------|---------------|------|
| R1          | Concrete      | m3   |

#### Suppliers
| supplier_id | supplier_name | location |
|-------------|---------------|----------|
| S1          | Supplier A    | City A   |

#### Periods
| period_id | period_name | mode   |
|-----------|-------------|--------|
| T1        | Week 1      | weekly |

#### Demand
| project_id | resource_id | period_id | demand_qty |
|------------|-------------|-----------|------------|
| P1         | R1          | T1        | 100        |

#### Supply
| supplier_id | resource_id | period_id | capacity_qty | unit_cost | quality_q | env_e | social_s |
|-------------|-------------|-----------|--------------|-----------|-----------|-------|----------|
| S1          | R1          | T1        | 150          | 50        | 8         | 2     | 7        |

#### Model (Optional)
| parameter      | value   |
|----------------|---------|
| objective_mode | epsilon |
| Budget         | 50000   |
| E_max          | 2000    |
| Q_min          | 7.5     |
| S_min          | 6.5     |
| K_default      | 2       |
| wC             | 1.0     |
| wE             | 0.5     |
| wQ             | 0.3     |
| wS             | 0.2     |

### 3. Upload and Configure

1. Open http://localhost:3000
2. Upload your Excel file
3. Select optimization method:
   - **Epsilon-Constraint** (default): Minimize cost with constraints
   - **Weighted Single Objective**: Custom weighted combination
4. Configure constraints (optional):
   - Budget cap
   - Environmental cap (E_max)
   - Minimum quality (Q_min)
   - Minimum social score (S_min)
   - Max suppliers per resource (K)
5. Select solver (CBC, GLPK, or Gurobi)
6. Click "Run Optimization"

### 4. View Results

Results page displays:
- **Status**: optimal, infeasible, or error
- **KPIs**: Total cost, environmental impact, quality, social scores
- **Selected Suppliers**: Which suppliers were chosen for each resource
- **Material Flows**: Detailed shipment quantities
- **Constraint Summary**: How constraints were satisfied
- **Download Button**: Export results to Excel

## MILP Model Details

### Decision Variables

- `x[i,r,s,t] >= 0`: Quantity shipped from supplier s of resource r to project i in period t
- `y[r,s] ∈ {0,1}`: Binary supplier selection for resource r

### Core Constraints

1. **Demand Satisfaction**: All project demands must be met
2. **Supplier Capacity**: Shipments cannot exceed supplier capacities
3. **Linking Constraint**: Big-M formulation linking x and y variables
4. **Supplier Count** (optional): Limit suppliers per resource
5. **Budget** (optional): Total cost constraint
6. **Environmental Cap** (optional): Maximum environmental impact
7. **Quality Minimum** (optional): Minimum average quality (linearized)
8. **Social Minimum** (optional): Minimum average social score (linearized)

### Objectives

**Epsilon-Constraint Mode** (default):
- Minimize: Total Cost
- Subject to: All constraints above

**Weighted Mode**:
- Minimize: `wC*TotalCost + wE*TotalEnv - wQ*TotalQuality - wS*TotalSocial`
- Linear formulation avoids ratio objectives

## API Endpoints

### POST /api/runs
Upload Excel file and create a new optimization run.

**Request**: multipart/form-data with Excel file

**Response**:
```json
{
  "run_id": "uuid",
  "summary": {
    "projects": 2,
    "resources": 2,
    "suppliers": 3,
    "periods": 3
  }
}
```

### POST /api/runs/{run_id}/solve
Solve the optimization model.

**Request**:
```json
{
  "objective_mode": "epsilon",
  "solver": "cbc",
  "budget": 50000,
  "e_max": 2000,
  "q_min": 7.5,
  "s_min": 6.5,
  "k_default": 2
}
```

**Response**:
```json
{
  "status": "optimal",
  "objective_mode": "epsilon",
  "objective_value": 24500.0,
  "kpis": {
    "total_cost": 24500.0,
    "total_env": 1250.5,
    "total_quality": 4200.0,
    "total_social": 3500.0,
    "avg_quality": 8.2,
    "avg_social": 7.1
  },
  "selected_suppliers": [...],
  "flows": [...],
  "constraint_summary": {...}
}
```

### GET /api/runs/{run_id}/download
Download Results.xlsx file.

## Testing

Run backend tests:

```bash
cd backend
pytest
```

Tests include:
- Data validation tests
- Small instance optimization with known optimal solution
- Constraint satisfaction tests
- KPI calculation tests
- Infeasibility detection tests

## Solver Configuration

### CBC (Default)
Open-source solver, automatically installed with Docker or via package manager.

### GLPK
Alternative open-source solver:
```bash
# Ubuntu/Debian
sudo apt-get install glpk-utils

# macOS
brew install glpk
```

### Gurobi
Commercial solver (requires license):
1. Install Gurobi: https://www.gurobi.com/downloads/
2. Set up license
3. Install Python package: `pip install gurobipy`
4. Select "gurobi" in UI

## Troubleshooting

### Infeasible Model
If the model is infeasible, check:
- Total capacity >= Total demand
- Budget is sufficient for minimum cost solution
- Environmental cap is not too strict
- Quality/social minimums are achievable
- Supplier count limit is not too restrictive

### Solver Not Found
Ensure the solver is installed:
```bash
# Test CBC
cbc -v

# Test GLPK
glpsol --version
```

### CORS Issues
If frontend cannot connect to backend, check:
- Backend is running on port 8000
- CORS_ORIGINS in backend/.env includes frontend URL
- No firewall blocking connections

## Performance Notes

- Small instances (< 100 variables): Solve in seconds
- Medium instances (100-1000 variables): Solve in seconds to minutes
- Large instances (> 1000 variables): May require commercial solver (Gurobi)
- Binary variables (y) increase complexity significantly

## License

This project is provided as-is for educational and commercial use.

## Support

For issues, questions, or contributions, please refer to the project repository.

---

**Built with**: FastAPI • Pyomo • Nuxt 3 • TailwindCSS • CBC Solver
