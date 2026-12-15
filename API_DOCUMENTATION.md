# API Documentation - Supply Chain Optimizer

## Base URL

**Development:** `http://localhost:8000`  
**Production:** `https://yourdomain.com`

## Authentication

Currently no authentication required. For production deployment, consider adding:
- API keys
- JWT tokens
- OAuth 2.0

---

## Endpoints

### 1. Health Check

**GET** `/health`

Check if the backend service is running.

**Response:**
```json
{
  "status": "healthy"
}
```

**Status Codes:**
- `200 OK`: Service is running

---

### 2. Root Endpoint

**GET** `/`

Get API information.

**Response:**
```json
{
  "message": "Sustainable Construction Supply Chain Optimizer API",
  "version": "1.0.0",
  "docs": "/docs"
}
```

---

### 3. Create Optimization Run

**POST** `/api/runs`

Upload an Excel file and create a new optimization run.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:** 
  - `file`: Excel file (.xlsx or .xls)

**Example (curl):**
```bash
curl -X POST http://localhost:8000/api/runs \
  -F "file=@data.xlsx"
```

**Example (JavaScript):**
```javascript
const formData = new FormData()
formData.append('file', fileInput.files[0])

const response = await fetch('http://localhost:8000/api/runs', {
  method: 'POST',
  body: formData
})

const data = await response.json()
```

**Success Response (200 OK):**
```json
{
  "run_id": "550e8400-e29b-41d4-a716-446655440000",
  "summary": {
    "projects": 2,
    "resources": 2,
    "suppliers": 3,
    "periods": 3,
    "demand_records": 5,
    "supply_records": 15,
    "model_config": {
      "objective_mode": "epsilon",
      "Budget": 50000,
      "E_max": 2000,
      "Q_min": 7.5,
      "S_min": 6.5,
      "K_default": 2
    }
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "detail": {
    "message": "Validation failed",
    "errors": [
      {
        "sheet": "Demand",
        "message": "Invalid project_id: P999",
        "row": 3,
        "column": "project_id"
      }
    ]
  }
}
```

**Error Response (500 Internal Server Error):**
```json
{
  "detail": "Error processing file: [error message]"
}
```

**Status Codes:**
- `200 OK`: File uploaded and validated successfully
- `400 Bad Request`: Invalid file or validation errors
- `500 Internal Server Error`: Server error

---

### 4. Solve Optimization Model

**POST** `/api/runs/{run_id}/solve`

Solve the optimization model for a specific run.

**Path Parameters:**
- `run_id` (string, required): UUID of the run

**Request Body:**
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

**Request Fields:**

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| objective_mode | string | No | "epsilon" | "epsilon" or "weighted" |
| solver | string | No | "cbc" | "cbc", "glpk", or "gurobi" |
| budget | number | No | null | Budget cap |
| e_max | number | No | null | Environmental impact cap |
| q_min | number | No | null | Minimum average quality |
| s_min | number | No | null | Minimum average social score |
| k_default | integer | No | null | Max suppliers per resource |
| weights | object | No | null | Required for weighted mode |

**Weights Object (for weighted mode):**
```json
{
  "wC": 1.0,    // Cost weight
  "wE": 0.5,    // Environmental weight
  "wQ": 0.3,    // Quality weight
  "wS": 0.2     // Social weight
}
```

**Example (curl):**
```bash
curl -X POST http://localhost:8000/api/runs/550e8400-e29b-41d4-a716-446655440000/solve \
  -H "Content-Type: application/json" \
  -d '{
    "objective_mode": "epsilon",
    "solver": "cbc",
    "budget": 50000,
    "e_max": 2000,
    "q_min": 7.5,
    "s_min": 6.5
  }'
```

**Success Response (200 OK) - Optimal:**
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
  "selected_suppliers": [
    {
      "resource_id": "R1",
      "supplier_id": "S1",
      "selected": 1
    },
    {
      "resource_id": "R2",
      "supplier_id": "S2",
      "selected": 1
    }
  ],
  "flows": [
    {
      "project_id": "P1",
      "resource_id": "R1",
      "supplier_id": "S1",
      "period_id": "T1",
      "quantity": 100.0
    }
  ],
  "constraint_summary": {
    "budget_used": 24500.0,
    "budget_cap": 50000.0,
    "env_used": 1250.5,
    "env_cap": 2000.0,
    "avg_quality": 8.2,
    "q_min": 7.5,
    "avg_social": 7.1,
    "s_min": 6.5,
    "suppliers_per_resource": {
      "R1": 1,
      "R2": 1
    },
    "k_default": 2
  },
  "error_message": null,
  "suggestions": null
}
```

**Success Response (200 OK) - Infeasible:**
```json
{
  "status": "infeasible",
  "objective_mode": "epsilon",
  "objective_value": null,
  "kpis": null,
  "selected_suppliers": null,
  "flows": null,
  "constraint_summary": null,
  "error_message": "Model is infeasible. Check constraints.",
  "suggestions": [
    "Total capacity (450) is less than total demand (500). Increase supplier capacities.",
    "Environmental cap (E_max=2000) may be too strict. Try increasing it.",
    "Minimum quality constraint (Q_min=7.5) may be too high. Try lowering it."
  ]
}
```

**Success Response (200 OK) - Error:**
```json
{
  "status": "error",
  "objective_mode": "epsilon",
  "objective_value": null,
  "kpis": null,
  "selected_suppliers": null,
  "flows": null,
  "constraint_summary": null,
  "error_message": "No executable found for solver 'cbc'",
  "suggestions": null
}
```

**Error Response (400 Bad Request):**
```json
{
  "detail": "Weights required for weighted objective mode"
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "Run not found"
}
```

**Error Response (500 Internal Server Error):**
```json
{
  "detail": "Error solving model: [error message]"
}
```

**Status Codes:**
- `200 OK`: Solve completed (check status field for optimal/infeasible/error)
- `400 Bad Request`: Invalid request parameters
- `404 Not Found`: Run ID not found
- `500 Internal Server Error`: Server error

---

### 5. Download Results

**GET** `/api/runs/{run_id}/download`

Download the Excel results file.

**Path Parameters:**
- `run_id` (string, required): UUID of the run

**Example (curl):**
```bash
curl -X GET http://localhost:8000/api/runs/550e8400-e29b-41d4-a716-446655440000/download \
  -o Results.xlsx
```

**Example (JavaScript):**
```javascript
const url = `http://localhost:8000/api/runs/${runId}/download`
window.location.href = url  // Triggers download
```

**Success Response:**
- **Content-Type:** `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`
- **Content-Disposition:** `attachment; filename="Results.xlsx"`
- **Body:** Binary Excel file

**Error Response (404 Not Found):**
```json
{
  "detail": "Results file not found"
}
```

**Status Codes:**
- `200 OK`: File download started
- `404 Not Found`: Results file not found

---

## Data Models

### Run Summary

```typescript
{
  run_id: string,              // UUID
  summary: {
    projects: number,
    resources: number,
    suppliers: number,
    periods: number,
    demand_records: number,
    supply_records: number,
    model_config: object
  }
}
```

### Solve Request

```typescript
{
  objective_mode: "epsilon" | "weighted",
  solver?: "cbc" | "glpk" | "gurobi",
  budget?: number,
  e_max?: number,
  q_min?: number,
  s_min?: number,
  k_default?: number,
  weights?: {
    wC: number,
    wE: number,
    wQ: number,
    wS: number
  }
}
```

### Solve Response

```typescript
{
  status: "optimal" | "infeasible" | "error",
  objective_mode: string,
  objective_value: number | null,
  kpis: {
    total_cost: number,
    total_env: number,
    total_quality: number,
    total_social: number,
    avg_quality: number,
    avg_social: number
  } | null,
  selected_suppliers: Array<{
    resource_id: string,
    supplier_id: string,
    selected: 1
  }> | null,
  flows: Array<{
    project_id: string,
    resource_id: string,
    supplier_id: string,
    period_id: string,
    quantity: number
  }> | null,
  constraint_summary: {
    budget_used?: number,
    budget_cap?: number,
    env_used: number,
    env_cap?: number,
    avg_quality: number,
    q_min?: number,
    avg_social: number,
    s_min?: number,
    suppliers_per_resource?: object,
    k_default?: number
  } | null,
  error_message: string | null,
  suggestions: string[] | null
}
```

---

## Error Handling

### Error Response Format

All errors follow this format:

```json
{
  "detail": "Error message" | {
    "message": "Error description",
    "errors": [...]
  }
}
```

### Common Error Codes

| Code | Meaning | Common Causes |
|------|---------|---------------|
| 400 | Bad Request | Invalid file, validation errors, missing parameters |
| 404 | Not Found | Run ID doesn't exist, results not generated |
| 405 | Method Not Allowed | Wrong HTTP method |
| 500 | Internal Server Error | Solver errors, file I/O errors, unexpected exceptions |

### Validation Errors

Validation errors include detailed information:

```json
{
  "detail": {
    "message": "Validation failed",
    "errors": [
      {
        "sheet": "Demand",
        "message": "Invalid project_id: P999",
        "row": 3,
        "column": "project_id"
      },
      {
        "sheet": "Supply",
        "message": "Negative capacity_qty: -10",
        "row": 5,
        "column": "capacity_qty"
      }
    ]
  }
}
```

---

## Rate Limiting

Currently no rate limiting implemented.

**Recommended for production:**
- 100 requests per minute per IP
- 10 solve requests per hour per IP
- Implement using middleware or API gateway

---

## CORS Configuration

**Development:**
- Allowed origins: `http://localhost:3000`
- All methods allowed
- Credentials allowed

**Production:**
- Configure `CORS_ORIGINS` environment variable
- Example: `CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com`

---

## Interactive API Documentation

FastAPI provides automatic interactive documentation:

**Swagger UI:** `http://localhost:8000/docs`
- Interactive API testing
- Request/response examples
- Schema documentation

**ReDoc:** `http://localhost:8000/redoc`
- Alternative documentation format
- Better for reading

---

## Code Examples

### Python

```python
import requests

# Upload file
with open('data.xlsx', 'rb') as f:
    files = {'file': f}
    response = requests.post('http://localhost:8000/api/runs', files=files)
    run_data = response.json()
    run_id = run_data['run_id']

# Solve
solve_request = {
    'objective_mode': 'epsilon',
    'solver': 'cbc',
    'budget': 50000,
    'e_max': 2000,
    'q_min': 7.5
}
response = requests.post(
    f'http://localhost:8000/api/runs/{run_id}/solve',
    json=solve_request
)
results = response.json()

# Download
response = requests.get(f'http://localhost:8000/api/runs/{run_id}/download')
with open('Results.xlsx', 'wb') as f:
    f.write(response.content)
```

### JavaScript (Fetch API)

```javascript
// Upload file
const formData = new FormData()
formData.append('file', fileInput.files[0])

const uploadResponse = await fetch('http://localhost:8000/api/runs', {
  method: 'POST',
  body: formData
})
const { run_id } = await uploadResponse.json()

// Solve
const solveRequest = {
  objective_mode: 'epsilon',
  solver: 'cbc',
  budget: 50000,
  e_max: 2000,
  q_min: 7.5
}

const solveResponse = await fetch(
  `http://localhost:8000/api/runs/${run_id}/solve`,
  {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(solveRequest)
  }
)
const results = await solveResponse.json()

// Download
window.location.href = `http://localhost:8000/api/runs/${run_id}/download`
```

### cURL

```bash
# Upload
RUN_ID=$(curl -X POST http://localhost:8000/api/runs \
  -F "file=@data.xlsx" \
  | jq -r '.run_id')

# Solve
curl -X POST http://localhost:8000/api/runs/$RUN_ID/solve \
  -H "Content-Type: application/json" \
  -d '{
    "objective_mode": "epsilon",
    "solver": "cbc",
    "budget": 50000,
    "e_max": 2000,
    "q_min": 7.5
  }' \
  | jq '.'

# Download
curl -X GET http://localhost:8000/api/runs/$RUN_ID/download \
  -o Results.xlsx
```

---

## Versioning

Current version: **1.0.0**

Future versions will use URL versioning:
- v1: `/api/v1/runs`
- v2: `/api/v2/runs`

---

## Support

For issues or questions:
1. Check `TROUBLESHOOTING.md`
2. Review `USER_GUIDE.md`
3. Check API documentation at `/docs`
4. Review error messages and suggestions
