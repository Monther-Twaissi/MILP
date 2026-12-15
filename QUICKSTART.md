# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Generate Sample Template

```bash
cd scripts
python generate_template.py sample_data.xlsx
```

This creates a sample Excel file with realistic supply chain data.

### Step 2: Start the Application

**Option A: Using Docker (Easiest)**
```bash
docker-compose up --build
```

**Option B: Manual Setup**

Terminal 1 (Backend):
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Terminal 2 (Frontend):
```bash
cd frontend
npm install
npm run dev
```

### Step 3: Access the Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Step 4: Run Your First Optimization

1. Open http://localhost:3000
2. Upload the `sample_data.xlsx` file
3. Keep default settings (Epsilon-Constraint mode)
4. Click "Run Optimization"
5. View results and download Excel report

## 📊 Understanding Results

### Status Types
- **optimal**: Solution found successfully
- **infeasible**: No solution exists (constraints too strict)
- **error**: Solver or configuration issue

### Key Metrics
- **Total Cost**: Minimize this in epsilon mode
- **Environmental Impact**: Lower is better
- **Quality Score**: Higher is better (8-10 is excellent)
- **Social Score**: Higher is better (7-10 is excellent)

## 🔧 Common Configurations

### Minimize Cost Only
- Mode: Epsilon-Constraint
- Leave all constraints empty
- This finds the cheapest solution

### Balance Cost and Environment
- Mode: Weighted
- wC: 1.0, wE: 0.5, wQ: 0.0, wS: 0.0
- This balances cost and environmental impact

### High Quality Required
- Mode: Epsilon-Constraint
- Set Q_min: 8.0
- This ensures average quality ≥ 8.0

### Limited Budget
- Mode: Epsilon-Constraint
- Set Budget: 30000
- This enforces a strict budget cap

## 🐛 Troubleshooting

### "Solver not found"
Install CBC solver:
- Ubuntu: `sudo apt-get install coinor-cbc`
- macOS: `brew install cbc`
- Windows: Download from CBC releases page

### "Model is infeasible"
Try:
1. Increase Budget cap
2. Increase E_max (environmental cap)
3. Decrease Q_min or S_min
4. Increase K_default (more suppliers allowed)
5. Check that total capacity ≥ total demand

### Frontend can't connect to backend
1. Ensure backend is running on port 8000
2. Check CORS settings in backend/.env.example
3. Try http://localhost:3000 (not 127.0.0.1)

## 📝 Excel File Tips

### Required Sheets
All 7 sheets must exist: Projects, Resources, Suppliers, Periods, Demand, Supply, Model

### Common Mistakes
- Missing column names (must match exactly)
- Duplicate IDs in master data
- References to non-existent IDs
- Negative quantities
- Empty cells in required columns

### Data Validation
The system validates:
- All IDs are unique
- All references exist
- All quantities are non-negative
- Model config parameters are valid

## 🎯 Next Steps

1. **Customize the template** with your real data
2. **Experiment with constraints** to understand trade-offs
3. **Compare epsilon vs weighted** modes
4. **Run sensitivity analysis** by varying parameters
5. **Export results** to Excel for further analysis

## 💡 Pro Tips

- Start with small datasets to test quickly
- Use epsilon mode for most cases (it's more intuitive)
- Set realistic constraints based on your domain knowledge
- Review infeasibility suggestions carefully
- Download results Excel for detailed analysis
- CBC solver is fast enough for most problems (<1000 variables)

## 📚 Learn More

See README.md for:
- Complete API documentation
- Detailed model formulation
- Advanced solver configuration
- Testing instructions
- Deployment guide
