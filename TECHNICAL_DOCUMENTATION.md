# Technical Documentation - Supply Chain Optimizer

## Table of Contents
1. [System Architecture](#system-architecture)
2. [Backend Implementation](#backend-implementation)
3. [Frontend Implementation](#frontend-implementation)
4. [MILP Model Formulation](#milp-model-formulation)
5. [Database & Storage](#database--storage)
6. [Deployment](#deployment)

---

## System Architecture

### Overview

The application follows a client-server architecture with clear separation of concerns:

```
┌─────────────────┐         HTTP/JSON          ┌─────────────────┐
│                 │ ◄─────────────────────────► │                 │
│  Frontend       │                             │   Backend       │
│  (Nuxt 3)       │                             │   (FastAPI)     │
│  Port 3000      │                             │   Port 8000     │
│                 │                             │                 │
└─────────────────┘                             └────────┬────────┘
                                                         │
                                                         ▼
                                                  ┌─────────────┐
                                                  │   Pyomo     │
                                                  │   Model     │
                                                  └──────┬──────┘
                                                         │
                                                         ▼
                                                  ┌─────────────┐
                                                  │ CBC Solver  │
                                                  └─────────────┘
```

### Technology Stack

**Frontend:**
- Framework: Nuxt 3.10.0
- Language: JavaScript (ES6+)
- UI: TailwindCSS 3.x
- Charts: Chart.js 4.4.1
- State: Vue 3 Composition API

**Backend:**
- Framework: FastAPI 0.109.0
- Language: Python 3.11+
- MILP: Pyomo 6.7.0
- Excel: pandas 2.2.0 + openpyxl 3.1.2
- Validation: Pydantic 2.5.3

**Solver:**
- Primary: CBC 2.10.11
- Alternatives: GLPK, Gurobi

---

## Backend Implementation

### Project Structure

```
backend/
├── app/
│   ├── main.py                 # FastAPI application entry
│   ├── api/
│   │   └── routes.py           # API endpoints
│   ├── services/
│   │   ├── excel_io.py         # Excel reading/writing
│   │   ├── validate.py         # Data validation
│   │   ├── model_builder.py   # MILP model construction
│   │   ├── solver.py           # Solver interface
│   │   └── metrics.py          # KPI calculations
│   └── schemas/
│       ├── requests.py         # Request models
│       └── responses.py        # Response models
├── tests/
│   ├── test_validation.py
│   └── test_small_instance.py
├── data/runs/                  # Runtime data storage
├── requirements.txt
└── .env
```

### Core Services

#### 1. Excel I/O Service (`excel_io.py`)

**ExcelReader Class:**
```python
class ExcelReader:
    REQUIRED_SHEETS = {
        'Projects': ['project_id', 'project_name', 'region'],
        'Resources': ['resource_id', 'resource_name', 'unit'],
        # ... other sheets
    }
    
    def read(self) -> Dict[str, Any]:
        # Reads all sheets, validates structure
        # Returns normalized dictionary
```

**Key Methods:**
- `read()`: Reads Excel file, validates sheet existence and columns
- `_parse_model_sheet()`: Extracts model configuration parameters
- `to_normalized_dict()`: Converts DataFrames to dictionaries

**ExcelWriter Class:**
```python
class ExcelWriter:
    def write_results(self, results: Dict[str, Any]):
        # Creates multi-sheet Excel with:
        # - Summary (KPIs, settings)
        # - SelectedSuppliers
        # - Flows
        # - ByProject aggregation
        # - BySupplier aggregation
```

#### 2. Validation Service (`validate.py`)

**ValidationError Class:**
- Stores sheet, message, row, column information
- Provides structured error reporting

**DataValidator Class:**
```python
class DataValidator:
    def validate(self) -> Tuple[bool, List[Dict]]:
        self._validate_ids()           # Check uniqueness
        self._validate_references()    # Check foreign keys
        self._validate_non_negative()  # Check value ranges
        self._validate_model_config()  # Check parameters
        return is_valid, errors
```

**Validation Rules:**
1. All IDs must be unique within their sheet
2. All references must exist (demand → projects/resources/periods)
3. Quantities must be non-negative
4. objective_mode must be 'epsilon' or 'weighted'
5. Weighted mode requires all four weights

#### 3. Model Builder Service (`model_builder.py`)

**MILPModelBuilder Class:**

Constructs Pyomo ConcreteModel with:

**Sets:**
- `I`: Projects
- `R`: Resources
- `S`: Suppliers
- `T`: Periods
- `IRT`: Valid (project, resource, period) combinations
- `RST`: Valid (resource, supplier, period) combinations
- `RS`: Valid (resource, supplier) combinations

**Parameters:**
- `demand[i,r,t]`: Demand quantity
- `capacity[r,s,t]`: Supplier capacity
- `unit_cost[r,s,t]`: Cost per unit
- `quality_q[r,s]`: Quality score
- `env_e[r,s]`: Environmental impact
- `social_s[r,s]`: Social score

**Variables:**
- `x[i,r,s,t]`: Continuous, ≥ 0 (shipment quantity)
- `y[r,s]`: Binary (supplier selection)

**Constraints:**
1. Demand satisfaction: `Σ_s x[i,r,s,t] ≥ demand[i,r,t]`
2. Capacity: `Σ_i x[i,r,s,t] ≤ capacity[r,s,t]`
3. Linking (Big-M): `x[i,r,s,t] ≤ M * y[r,s]` where `M = Σ_i demand[i,r,t]`
4. Supplier count: `Σ_s y[r,s] ≤ K[r]` (optional)
5. Budget: `Σ cost * x ≤ Budget` (optional)
6. Environmental: `Σ env * x ≤ E_max` (optional)
7. Quality minimum: `Σ quality * x ≥ Q_min * Σ x` (optional, linearized)
8. Social minimum: `Σ social * x ≥ S_min * Σ x` (optional, linearized)

**Objectives:**

*Epsilon Mode:*
```python
minimize: Σ unit_cost[r,s,t] * x[i,r,s,t]
```

*Weighted Mode:*
```python
minimize: wC*TotalCost + wE*TotalEnv - wQ*TotalQuality - wS*TotalSocial
```

**Important Implementation Details:**

1. **Constraint Skipping:** Constraints check for valid index combinations to avoid trivial True/False constraints
2. **Big-M Calculation:** Uses sum of demands as safe upper bound
3. **Linearization:** Quality and social constraints avoid division by using cross-multiplication

#### 4. Solver Service (`solver.py`)

**MILPSolver Class:**

```python
class MILPSolver:
    def solve(self, model) -> Tuple[str, Optional[float], Optional[str]]:
        # Returns: (status, objective_value, error_message)
        # Status: 'optimal', 'infeasible', 'error'
```

**Solver Interface:**
- Uses Pyomo's SolverFactory
- Supports CBC, GLPK, Gurobi
- Handles solver errors gracefully
- Provides infeasibility diagnostics

**Solution Extraction:**
```python
def extract_solution(self, model, data) -> Dict:
    # Extracts:
    # - selected_suppliers (y values)
    # - flows (x values > 1e-6)
```

**Infeasibility Suggestions:**
- Checks total capacity vs. demand
- Analyzes constraint tightness
- Provides actionable recommendations

#### 5. Metrics Service (`metrics.py`)

**MetricsCalculator Class:**

Computes KPIs from solved model:

```python
def calculate_kpis(self) -> Dict[str, float]:
    return {
        'total_cost': Σ cost * x,
        'total_env': Σ env * x,
        'total_quality': Σ quality * x,
        'total_social': Σ social * x,
        'avg_quality': total_quality / total_quantity,
        'avg_social': total_social / total_quantity
    }
```

```python
def calculate_constraint_summary(self) -> Dict:
    # Returns actual vs. limit for all constraints
```

### API Endpoints

#### POST /api/runs

**Purpose:** Upload Excel file and create optimization run

**Request:**
- Content-Type: multipart/form-data
- Body: Excel file

**Process:**
1. Generate unique run_id (UUID)
2. Save uploaded file
3. Read and parse Excel
4. Validate data
5. Store normalized JSON
6. Return summary

**Response:**
```json
{
  "run_id": "uuid",
  "summary": {
    "projects": 2,
    "resources": 2,
    "suppliers": 3,
    "periods": 3,
    "demand_records": 5,
    "supply_records": 15,
    "model_config": {...}
  }
}
```

**Error Handling:**
- 400: Validation errors with detailed error list
- 500: Server errors

#### POST /api/runs/{run_id}/solve

**Purpose:** Solve optimization model

**Request:**
```json
{
  "objective_mode": "epsilon",
  "solver": "cbc",
  "budget": 50000,
  "e_max": 2000,
  "q_min": 7.5,
  "s_min": 6.5,
  "k_default": 2,
  "weights": {
    "wC": 1.0,
    "wE": 0.5,
    "wQ": 0.3,
    "wS": 0.2
  }
}
```

**Process:**
1. Load input data from JSON
2. Build MILP model
3. Solve with selected solver
4. Extract solution
5. Calculate KPIs
6. Generate Excel results
7. Store results JSON
8. Return results

**Response:**
```json
{
  "status": "optimal",
  "objective_mode": "epsilon",
  "objective_value": 24500.0,
  "kpis": {...},
  "selected_suppliers": [...],
  "flows": [...],
  "constraint_summary": {...}
}
```

**Status Types:**
- `optimal`: Solution found
- `infeasible`: No feasible solution
- `error`: Solver error

#### GET /api/runs/{run_id}/download

**Purpose:** Download Results.xlsx

**Response:**
- Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
- File: Results.xlsx

---

## Frontend Implementation

### Project Structure

```
frontend/
├── pages/
│   ├── index.vue              # Upload & configuration
│   └── results/[run_id].vue   # Results display
├── components/
│   ├── UploadBox.vue          # File upload with drag-drop
│   ├── ObjectiveSelector.vue  # Method selection
│   ├── WeightsForm.vue        # Weight inputs
│   ├── EpsilonForm.vue        # Constraint inputs
│   ├── ResultsTables.vue      # Data tables
│   ├── KPICharts.vue          # Performance charts
│   └── ConstraintChart.vue    # Compliance charts
├── composables/
│   └── useApi.js              # API client
├── app.vue                    # Root layout
├── nuxt.config.js             # Configuration
└── package.json
```

### Key Components

#### UploadBox.vue

**Features:**
- Drag-and-drop file upload
- File type validation (.xlsx, .xls)
- Upload progress indication
- Summary display after upload

**Props:**
- `uploading`: Boolean
- `runSummary`: Object

**Events:**
- `@file-selected`: Emits selected file

#### ObjectiveSelector.vue

**Features:**
- Radio-style selection between epsilon and weighted
- Visual cards with descriptions
- Two-way binding with v-model

**Props:**
- `modelValue`: String ('epsilon' or 'weighted')

**Events:**
- `@update:modelValue`: Emits selected mode

#### WeightsForm.vue

**Features:**
- Four number inputs for weights
- Explanatory text
- Default values
- Two-way binding

**Props:**
- `modelValue`: Object {wC, wE, wQ, wS}

**Events:**
- `@update:modelValue`: Emits updated weights

#### KPICharts.vue

**Features:**
- 4 Chart.js visualizations
- Responsive design
- Color-coded metrics

**Charts:**
1. Cost & Environmental Impact (Bar)
2. Quality & Social Scores (Doughnut)
3. Supply by Supplier (Pie)
4. Demand by Project (Bar)

**Props:**
- `kpis`: Object
- `flows`: Array
- `selectedSuppliers`: Array

**Implementation:**
```javascript
onMounted(() => {
  if (props.kpis) {
    createCostEnvChart()
    createQualitySocialChart()
  }
  if (props.flows) {
    createSupplierChart()
    createProjectChart()
  }
})
```

#### ConstraintChart.vue

**Features:**
- Compliance percentage visualization
- Utilization charts
- Conditional rendering (only if constraints exist)

**Charts:**
1. Constraint Compliance % (Bar) - Green if satisfied, red if violated
2. Resource Utilization (Doughnut) - Shows usage vs. limits

### State Management

**Session Storage:**
- Results stored in `sessionStorage` with key `results_{run_id}`
- Persists during browser session
- Cleared on browser close

**Reactive State:**
```javascript
const runId = ref(null)
const runSummary = ref(null)
const uploading = ref(false)
const solving = ref(false)
const error = ref(null)
const objectiveMode = ref('epsilon')
const weights = ref({...})
```

### API Client (`useApi.js`)

```javascript
export const useApi = () => {
  const config = useRuntimeConfig()
  const apiBase = config.public.apiBase

  const createRun = async (file) => {
    const formData = new FormData()
    formData.append('file', file)
    const response = await fetch(`${apiBase}/api/runs`, {
      method: 'POST',
      body: formData
    })
    return await response.json()
  }

  const solveRun = async (runId, solveRequest) => {
    const response = await fetch(`${apiBase}/api/runs/${runId}/solve`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(solveRequest)
    })
    return await response.json()
  }

  const getDownloadUrl = (runId) => {
    return `${apiBase}/api/runs/${runId}/download`
  }

  return { createRun, solveRun, getDownloadUrl }
}
```

---

## MILP Model Formulation

### Mathematical Notation

**Sets:**
- I: Set of projects
- R: Set of resources
- S: Set of suppliers
- T: Set of time periods

**Parameters:**
- d_{irt}: Demand of resource r by project i in period t
- c_{rst}: Capacity of supplier s for resource r in period t
- p_{rst}: Unit price from supplier s for resource r in period t
- q_{rs}: Quality score of supplier s for resource r
- e_{rs}: Environmental impact of supplier s for resource r
- σ_{rs}: Social score of supplier s for resource r

**Decision Variables:**
- x_{irst} ∈ ℝ₊: Quantity shipped from supplier s of resource r to project i in period t
- y_{rs} ∈ {0,1}: 1 if supplier s is selected for resource r, 0 otherwise

### Epsilon-Constraint Formulation

**Objective:**
```
minimize Z = Σ_{i,r,s,t} p_{rst} · x_{irst}
```

**Constraints:**

1. Demand satisfaction:
```
Σ_s x_{irst} ≥ d_{irt}  ∀i,r,t
```

2. Capacity limits:
```
Σ_i x_{irst} ≤ c_{rst}  ∀r,s,t
```

3. Linking constraints (Big-M):
```
x_{irst} ≤ M_{rt} · y_{rs}  ∀i,r,s,t
where M_{rt} = Σ_i d_{irt}
```

4. Supplier count limit (optional):
```
Σ_s y_{rs} ≤ K_r  ∀r
```

5. Budget constraint (optional):
```
Σ_{i,r,s,t} p_{rst} · x_{irst} ≤ B
```

6. Environmental constraint (optional):
```
Σ_{i,r,s,t} e_{rs} · x_{irst} ≤ E_{max}
```

7. Quality constraint (linearized, optional):
```
Σ_{i,r,s,t} q_{rs} · x_{irst} ≥ Q_{min} · Σ_{i,r,s,t} x_{irst}
```

8. Social constraint (linearized, optional):
```
Σ_{i,r,s,t} σ_{rs} · x_{irst} ≥ S_{min} · Σ_{i,r,s,t} x_{irst}
```

### Weighted Objective Formulation

**Objective:**
```
minimize Z = w_C · TotalCost + w_E · TotalEnv - w_Q · TotalQuality - w_S · TotalSocial

where:
TotalCost = Σ_{i,r,s,t} p_{rst} · x_{irst}
TotalEnv = Σ_{i,r,s,t} e_{rs} · x_{irst}
TotalQuality = Σ_{i,r,s,t} q_{rs} · x_{irst}
TotalSocial = Σ_{i,r,s,t} σ_{rs} · x_{irst}
```

**Constraints:**
- Same as epsilon-constraint (1-4)
- Optional: 5-8 can still be applied

### Linearization Technique

**Problem:** Average quality Q̄ = (Σ q·x) / (Σ x) is nonlinear

**Solution:** Transform Q̄ ≥ Q_min to:
```
Σ q_{rs} · x_{irst} ≥ Q_{min} · Σ x_{irst}
```

This is linear and equivalent when Σ x > 0 (guaranteed by demand constraints).

### Model Complexity

**Variables:**
- Continuous: |I| × |R| × |S| × |T|
- Binary: |R| × |S|
- Total: O(|I|·|R|·|S|·|T| + |R|·|S|)

**Constraints:**
- Demand: |I| × |R| × |T|
- Capacity: |R| × |S| × |T|
- Linking: |I| × |R| × |S| × |T|
- Others: O(|R|)
- Total: O(|I|·|R|·|S|·|T|)

**Example Sizes:**
- Small: 2 projects, 2 resources, 3 suppliers, 3 periods = ~36 continuous + 6 binary = 42 variables
- Medium: 10 projects, 10 resources, 10 suppliers, 10 periods = ~10,000 continuous + 100 binary = 10,100 variables
- Large: 50 projects, 50 resources, 20 suppliers, 12 periods = ~600,000 continuous + 1,000 binary = 601,000 variables

---

## Database & Storage

### File-Based Storage

No traditional database used. Data stored as files:

```
data/runs/
└── {run_id}/
    ├── input.xlsx          # Original uploaded file
    ├── input.json          # Normalized data
    ├── results.json        # Optimization results
    └── Results.xlsx        # Excel export
```

**Advantages:**
- Simple deployment
- No database setup required
- Easy backup (copy folder)
- Portable

**Limitations:**
- No concurrent access control
- No query capabilities
- Manual cleanup required

### Data Flow

1. **Upload:** Excel → input.xlsx + input.json
2. **Solve:** input.json → Model → results.json + Results.xlsx
3. **Download:** Results.xlsx → User

### Cleanup

Manual cleanup recommended:
```bash
# Delete runs older than 30 days
find data/runs -type d -mtime +30 -exec rm -rf {} +
```

---

## Deployment

### Local Development

**Backend:**
```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
npm run dev
```

**Or use batch files:**
- `START_APP.bat`: Starts both
- `STOP_APP.bat`: Stops both

### Docker Deployment

**Build and run:**
```bash
docker-compose up --build
```

**Services:**
- Backend: http://localhost:8000
- Frontend: http://localhost:3000

**Docker Compose Configuration:**
```yaml
services:
  backend:
    build: ./backend
    ports: ["8000:8000"]
    volumes: ["./backend/data:/app/data"]
    environment:
      - SOLVER=cbc
      - CORS_ORIGINS=http://localhost:3000
  
  frontend:
    build: ./frontend
    ports: ["3000:3000"]
    environment:
      - API_BASE_URL=http://localhost:8000
    depends_on: [backend]
```

### Production Deployment

**Requirements:**
1. Python 3.11+ with CBC solver
2. Node.js 20+
3. Reverse proxy (nginx/Apache)
4. SSL certificate

**Recommended Stack:**
- **Cloud:** AWS EC2, DigitalOcean Droplet, Azure VM
- **Reverse Proxy:** nginx
- **Process Manager:** systemd or PM2
- **SSL:** Let's Encrypt

**nginx Configuration:**
```nginx
server {
    listen 80;
    server_name yourdomain.com;
    
    location / {
        proxy_pass http://localhost:3000;
    }
    
    location /api {
        proxy_pass http://localhost:8000;
    }
}
```

**Environment Variables:**
```bash
# Backend
SOLVER=cbc
CORS_ORIGINS=https://yourdomain.com
DATA_DIR=/var/app/data

# Frontend
API_BASE_URL=https://yourdomain.com
```

### Scaling Considerations

**Vertical Scaling:**
- More CPU for faster solving
- More RAM for larger problems
- SSD for faster I/O

**Horizontal Scaling:**
- Multiple backend instances behind load balancer
- Shared file storage (NFS, S3)
- Session affinity for run_id

**Performance Optimization:**
- Use Gurobi for large problems
- Pre-process data to reduce model size
- Cache frequently used templates
- Implement result pagination

---

## Security Considerations

### Input Validation
- File type checking (.xlsx only)
- File size limits
- Excel structure validation
- SQL injection prevention (no SQL used)

### CORS Configuration
- Whitelist specific origins
- No wildcard in production
- Credentials handling

### File Upload Security
- Unique run_id prevents collisions
- No user-controlled file paths
- Temporary file cleanup

### API Security
- Rate limiting (recommended for production)
- Authentication (not implemented, add if needed)
- HTTPS in production

### Data Privacy
- Files stored locally
- No external data transmission
- Manual data retention policy

---

## Testing

### Unit Tests

**Location:** `backend/tests/`

**Test Coverage:**
1. Data validation (test_validation.py)
2. Small instance optimization (test_small_instance.py)

**Run tests:**
```bash
cd backend
pytest
```

**Test Cases:**
- Valid data passes validation
- Duplicate IDs detected
- Invalid references caught
- Negative values rejected
- Small instance solves optimally
- KPIs calculated correctly

### Integration Testing

**Manual Test Procedure:**
1. Generate template
2. Upload to application
3. Run with epsilon mode
4. Verify optimal solution
5. Run with weighted mode
6. Compare results
7. Download Excel
8. Verify all sheets present

### Performance Testing

**Benchmark Problems:**
- Small: 2×2×3×3 (projects×resources×suppliers×periods)
- Medium: 10×10×10×10
- Large: 50×50×20×12

**Expected Solve Times (CBC):**
- Small: < 1 second
- Medium: 1-30 seconds
- Large: 1-10 minutes

---

## Maintenance

### Log Files

**Backend Logs:**
- Console output (uvicorn)
- Solver output (optional, set tee=True)

**Frontend Logs:**
- Browser console
- Network tab for API calls

### Monitoring

**Health Checks:**
- GET /health (backend)
- Check solver availability
- Disk space monitoring

### Backup

**What to backup:**
- `data/runs/` folder
- Configuration files (.env)
- Custom templates

**Backup frequency:**
- Daily for active runs
- Weekly for historical data

### Updates

**Backend Updates:**
1. Update requirements.txt
2. Test in development
3. Deploy to production
4. Restart service

**Frontend Updates:**
1. Update package.json
2. Run npm install
3. Test locally
4. Build and deploy

---

## Troubleshooting

See `TROUBLESHOOTING.md` for detailed troubleshooting guide.

**Common Issues:**
1. Solver not found → Install CBC
2. CORS errors → Check CORS_ORIGINS
3. Infeasible model → Relax constraints
4. Slow solving → Reduce problem size or use Gurobi
5. Memory errors → Increase system RAM or reduce model size

---

## Future Enhancements

**Potential Features:**
1. User authentication and multi-tenancy
2. Database backend (PostgreSQL)
3. Real-time solving progress
4. Scenario comparison tool
5. Historical data analysis
6. API rate limiting
7. Automated testing pipeline
8. Cloud deployment templates
9. Mobile-responsive improvements
10. Export to PDF reports

---

For user-facing documentation, see `USER_GUIDE.md`
For API reference, see `API_DOCUMENTATION.md`
