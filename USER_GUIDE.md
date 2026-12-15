# Sustainable Construction Supply Chain Optimizer - User Guide

## Table of Contents
1. [Introduction](#introduction)
2. [Getting Started](#getting-started)
3. [Excel File Preparation](#excel-file-preparation)
4. [Using the Application](#using-the-application)
5. [Understanding Results](#understanding-results)
6. [Optimization Methods](#optimization-methods)
7. [Best Practices](#best-practices)

---

## Introduction

The Sustainable Construction Supply Chain Optimizer is a web-based application that helps you optimize material procurement for construction projects. It uses Mixed Integer Linear Programming (MILP) to find the best combination of suppliers while considering:

- **Cost**: Minimize total procurement costs
- **Environmental Impact**: Reduce carbon footprint and environmental damage
- **Quality**: Ensure high-quality materials
- **Social Responsibility**: Support socially responsible suppliers

### Key Features
- Multi-project, multi-resource, multi-supplier optimization
- Time-period planning (weekly, monthly, or project stages)
- Two optimization methods: Epsilon-Constraint and Weighted Objectives
- Visual charts and detailed reports
- Excel-based input and output

---

## Getting Started

### Installation

1. **Install Python 3.11+**
   - Download from: https://python.org
   - Check "Add Python to PATH" during installation

2. **Install Node.js 20+**
   - Download from: https://nodejs.org

3. **Install CBC Solver**
   - See `INSTALL_CBC_WINDOWS.md` for detailed instructions
   - CBC is required to solve optimization problems

4. **Install Dependencies**
   - Backend: Already installed if you followed setup
   - Frontend: Run `npm install` in the frontend folder (one-time)

### Running the Application

**Simple Method:**
1. Double-click `START_APP.bat`
2. Wait 10-15 seconds for servers to start
3. Open browser to: http://localhost:3000

**To Stop:**
- Double-click `STOP_APP.bat`

---

## Excel File Preparation

### Required Sheets

Your Excel file must contain exactly 7 sheets with specific column names:

#### 1. Projects Sheet
Defines all construction projects.

| Column | Description | Example |
|--------|-------------|---------|
| project_id | Unique project identifier | P1, P2, P3 |
| project_name | Descriptive name | Building A, Bridge B |
| region | Geographic location | North, South, East |

#### 2. Resources Sheet
Defines materials/resources needed.

| Column | Description | Example |
|--------|-------------|---------|
| resource_id | Unique resource identifier | R1, R2, R3 |
| resource_name | Material name | Concrete, Steel, Timber |
| unit | Unit of measurement | m3, ton, m2 |

#### 3. Suppliers Sheet
Defines available suppliers.

| Column | Description | Example |
|--------|-------------|---------|
| supplier_id | Unique supplier identifier | S1, S2, S3 |
| supplier_name | Company name | ABC Materials, XYZ Supply |
| location | Supplier location | City A, City B |

#### 4. Periods Sheet
Defines time periods for planning.

| Column | Description | Example |
|--------|-------------|---------|
| period_id | Unique period identifier | T1, T2, T3 |
| period_name | Descriptive name | Week 1, Month 1, Phase 1 |
| mode | Planning mode | weekly, monthly, stages |

#### 5. Demand Sheet
Specifies how much of each resource each project needs in each period.

| Column | Description | Example |
|--------|-------------|---------|
| project_id | Project requiring material | P1 |
| resource_id | Material needed | R1 |
| period_id | When it's needed | T1 |
| demand_qty | Quantity needed | 100 |

**Important:** Every combination must reference valid IDs from other sheets.

#### 6. Supply Sheet
Defines supplier capacities, costs, and sustainability metrics.

| Column | Description | Example | Range |
|--------|-------------|---------|-------|
| supplier_id | Supplier offering material | S1 | - |
| resource_id | Material offered | R1 | - |
| period_id | When available | T1 | - |
| capacity_qty | Maximum quantity available | 150 | ≥ 0 |
| unit_cost | Price per unit | 50.00 | ≥ 0 |
| quality_q | Quality score | 8.5 | 0-10 (higher is better) |
| env_e | Environmental impact | 2.3 | ≥ 0 (lower is better) |
| social_s | Social responsibility score | 7.0 | 0-10 (higher is better) |

**Sustainability Metrics Explained:**
- **quality_q**: Material quality (8-10 = excellent, 6-8 = good, <6 = poor)
- **env_e**: Carbon footprint, pollution, waste (lower values are better)
- **social_s**: Fair wages, safety, community impact (higher values are better)

#### 7. Model Sheet (Optional)
Configure default optimization parameters.

| Parameter | Description | Example |
|-----------|-------------|---------|
| objective_mode | epsilon or weighted | epsilon |
| Budget | Maximum total cost | 50000 |
| E_max | Environmental cap | 2000 |
| Q_min | Minimum average quality | 7.5 |
| S_min | Minimum average social score | 6.5 |
| K_default | Max suppliers per resource | 2 |
| wC | Cost weight (weighted mode) | 1.0 |
| wE | Environmental weight | 0.5 |
| wQ | Quality weight | 0.3 |
| wS | Social weight | 0.2 |

**Note:** Model sheet parameters can be overridden in the web interface.

### Generating a Template

Run this command to create a sample Excel file:
```bash
cd scripts
python generate_template.py my_template.xlsx
```

This creates a complete example with realistic data you can modify.

---

## Using the Application

### Step 1: Upload Excel File

1. Open http://localhost:3000
2. Drag and drop your Excel file or click to browse
3. Wait for validation (2-5 seconds)
4. Review the summary:
   - Number of projects, resources, suppliers, periods
   - Number of demand and supply records

**If validation fails:**
- Check error messages for specific sheet/column/row issues
- Common errors:
  - Missing required sheets or columns
  - Duplicate IDs
  - Invalid references (e.g., demand for non-existent project)
  - Negative quantities

### Step 2: Choose Optimization Method

#### Epsilon-Constraint Method (Default - Recommended)

**What it does:**
- Minimizes total cost
- Enforces hard limits on environmental impact, quality, and social scores

**When to use:**
- You have clear limits (e.g., "budget must not exceed $50,000")
- You want the cheapest solution that meets your standards
- You need to comply with regulations or policies

**Parameters:**
- **Budget**: Maximum total cost allowed (leave empty for no limit)
- **E_max**: Maximum environmental impact (leave empty for no limit)
- **Q_min**: Minimum average quality score (e.g., 7.5 means average quality ≥ 7.5)
- **S_min**: Minimum average social score
- **K**: Maximum number of suppliers per resource (reduces complexity)

**Example:** "Find the cheapest solution where environmental impact ≤ 2000, quality ≥ 7.5, and social ≥ 6.5"

#### Weighted Single Objective Method

**What it does:**
- Combines all objectives into one weighted score
- Minimizes: wC×Cost + wE×Environment - wQ×Quality - wS×Social

**When to use:**
- You want to balance multiple objectives
- No hard limits, just preferences
- You can assign relative importance to each factor

**Parameters:**
- **wC**: Cost weight (default 1.0) - higher = cost matters more
- **wE**: Environmental weight (default 0.5)
- **wQ**: Quality weight (default 0.3) - note: negative in formula, so higher weight = prefer higher quality
- **wS**: Social weight (default 0.2)

**Example:** "Balance cost and environment equally, with some consideration for quality"
- wC = 1.0, wE = 1.0, wQ = 0.5, wS = 0.5

**Important:** Weights are NOT used in epsilon-constraint mode.

### Step 3: Configure Constraints (Optional)

Even in weighted mode, you can add hard constraints:
- Budget cap
- Environmental limit
- Minimum quality/social requirements
- Supplier count limits

### Step 4: Select Solver

- **CBC** (default): Free, open-source, good for most problems
- **GLPK**: Alternative free solver
- **Gurobi**: Commercial solver (faster for large problems, requires license)

### Step 5: Run Optimization

1. Click "Run Optimization"
2. Wait for solver (typically 1-30 seconds for small-medium problems)
3. Automatically redirected to results page

**If solving takes too long:**
- Reduce number of periods
- Reduce number of suppliers
- Add tighter constraints to reduce search space
- Consider using Gurobi for large problems

---

## Understanding Results

### Result Status

- **Optimal**: Solution found! This is the best possible solution.
- **Infeasible**: No solution exists that satisfies all constraints.
- **Error**: Solver or configuration problem.

### Infeasible Results

If the model is infeasible, you'll see suggestions like:
- "Total capacity (X) is less than total demand (Y)" → Increase supplier capacities
- "Budget (X) is insufficient. Minimum cost is approximately Y" → Increase budget
- "Environmental cap too strict" → Increase E_max
- "Quality minimum too high" → Lower Q_min

**How to fix:**
1. Review suggestions carefully
2. Adjust constraints (increase caps, decrease minimums)
3. Add more suppliers or increase capacities
4. Re-run optimization

### Key Performance Indicators (KPIs)

#### Total Cost
- Sum of all procurement costs
- Lower is better
- In epsilon mode, this is minimized

#### Total Environmental Impact
- Sum of environmental scores × quantities
- Lower is better
- Should be ≤ E_max if specified

#### Total Quality Score
- Sum of quality scores × quantities
- Higher is better
- Average Quality = Total Quality / Total Quantity

#### Total Social Score
- Sum of social scores × quantities
- Higher is better
- Average Social = Total Social / Total Quantity

#### Average Quality
- Weighted average quality across all shipments
- Should be ≥ Q_min if specified
- Range: 0-10 (aim for ≥ 7)

#### Average Social
- Weighted average social score
- Should be ≥ S_min if specified
- Range: 0-10 (aim for ≥ 6)

### Visual Charts

#### 1. Performance Overview
- **Cost & Environmental Impact Bar Chart**: Compare these two metrics
- **Quality & Social Doughnut Chart**: See proportional contribution

#### 2. Resource Distribution
- **Supply by Supplier Pie Chart**: Which suppliers are providing what percentage
- **Demand by Project Bar Chart**: Material quantities per project

#### 3. Constraint Compliance
- **Compliance Percentage**: Shows if constraints are satisfied (green) or violated (red)
- **Resource Utilization**: How much of budget/environmental cap is used

### Selected Suppliers Table

Lists which suppliers were chosen for each resource:
- Shows resource-supplier pairs
- Only suppliers with y = 1 (selected) are shown
- Helps you know which contracts to sign

### Material Flows Table

Detailed shipment plan:
- Project, Resource, Supplier, Period, Quantity
- Tells you exactly what to order, when, and from whom
- Use this for procurement planning

### Aggregated Views

**By Project:**
- Total quantities delivered to each project
- Verify all project needs are met

**By Supplier:**
- Total quantities from each supplier
- Useful for contract negotiations

### Downloading Results

Click "Download Excel Results" to get a comprehensive Excel file with:
- Summary sheet (KPIs, settings, constraints)
- Selected Suppliers
- Material Flows
- Aggregations by Project and Supplier

Use this for:
- Reporting to stakeholders
- Further analysis in Excel
- Record keeping

---

## Optimization Methods - Detailed Comparison

### Epsilon-Constraint Method

**Mathematical Formulation:**
```
Minimize: Total Cost

Subject to:
- Demand satisfaction (all projects get what they need)
- Supplier capacity limits
- Budget ≤ Budget_cap (if specified)
- Environmental Impact ≤ E_max (if specified)
- Average Quality ≥ Q_min (if specified)
- Average Social ≥ S_min (if specified)
- Supplier count ≤ K per resource (if specified)
```

**Advantages:**
✅ Clear, interpretable results
✅ Guarantees constraint satisfaction
✅ Easy to explain to stakeholders
✅ Aligns with regulatory requirements
✅ Predictable behavior

**Disadvantages:**
❌ Requires knowing exact constraint values
❌ May be infeasible if constraints too strict
❌ Doesn't show trade-offs between objectives

**Best for:**
- Regulatory compliance scenarios
- When you have clear policies (e.g., "quality must be ≥ 7")
- Cost minimization with sustainability guardrails
- Government or public sector projects

### Weighted Single Objective Method

**Mathematical Formulation:**
```
Minimize: wC × TotalCost + wE × TotalEnv - wQ × TotalQuality - wS × TotalSocial

Subject to:
- Demand satisfaction
- Supplier capacity limits
- Optional: Budget, E_max, Q_min, S_min constraints
```

**Advantages:**
✅ Flexible trade-offs between objectives
✅ No need for exact constraint values
✅ Can explore different weight scenarios
✅ Rarely infeasible (unless hard constraints added)

**Disadvantages:**
❌ Harder to interpret weights
❌ Results depend heavily on weight choice
❌ May not satisfy implicit requirements
❌ Difficult to explain to non-technical stakeholders

**Best for:**
- Exploratory analysis
- When objectives are preferences, not requirements
- Comparing different priority scenarios
- Private sector with flexibility

### Choosing Weights (Weighted Method)

**Cost Weight (wC):**
- Default: 1.0
- Increase if cost is critical
- Example: wC = 2.0 makes cost twice as important

**Environmental Weight (wE):**
- Default: 0.5
- Increase for green initiatives
- Example: wE = 1.0 balances cost and environment equally

**Quality Weight (wQ):**
- Default: 0.3
- Increase for high-quality requirements
- Note: Negative in formula, so higher weight = prefer higher quality

**Social Weight (wS):**
- Default: 0.2
- Increase for social responsibility focus

**Weight Selection Tips:**
1. Start with defaults
2. Run optimization
3. Review results
4. Adjust weights based on what you want to improve
5. Re-run and compare

**Example Scenarios:**

*Cost-focused:*
- wC = 1.0, wE = 0.1, wQ = 0.1, wS = 0.1

*Balanced:*
- wC = 1.0, wE = 1.0, wQ = 0.5, wS = 0.5

*Sustainability-focused:*
- wC = 0.5, wE = 1.0, wQ = 1.0, wS = 1.0

---

## Best Practices

### Data Preparation

1. **Start Small**
   - Test with 2-3 projects, 2-3 resources first
   - Verify results make sense
   - Scale up gradually

2. **Validate Data**
   - Ensure total capacity ≥ total demand
   - Check for typos in IDs
   - Verify cost and sustainability metrics are realistic

3. **Use Consistent Units**
   - All costs in same currency
   - All quantities in same units per resource
   - Environmental scores on same scale

4. **Quality Metrics**
   - Use 0-10 scale consistently
   - Document what each score means
   - Get input from domain experts

### Constraint Setting

1. **Start Loose**
   - Begin with no constraints
   - See what the unconstrained solution looks like
   - Add constraints gradually

2. **Realistic Limits**
   - Don't set E_max lower than best possible case
   - Don't set Q_min higher than best supplier
   - Leave some margin for feasibility

3. **Budget Planning**
   - Calculate minimum possible cost first
   - Add 10-20% buffer for realistic budget
   - Consider price fluctuations

### Running Optimizations

1. **Iterative Approach**
   - Run with default settings first
   - Analyze results
   - Adjust parameters
   - Re-run and compare

2. **Scenario Analysis**
   - Save multiple Excel files with different parameters
   - Compare results side-by-side
   - Document assumptions for each scenario

3. **Sensitivity Analysis**
   - Try different constraint values
   - See how results change
   - Identify critical constraints

### Interpreting Results

1. **Sanity Checks**
   - Do selected suppliers make sense?
   - Are quantities reasonable?
   - Is total cost in expected range?

2. **Constraint Compliance**
   - Verify all constraints are satisfied
   - Check compliance percentages in charts
   - Investigate any violations

3. **Practical Considerations**
   - Can you actually work with selected suppliers?
   - Are delivery schedules realistic?
   - Consider factors not in model (reliability, relationships)

### Common Pitfalls

❌ **Setting impossible constraints**
- Solution: Relax constraints gradually until feasible

❌ **Ignoring capacity limits**
- Solution: Ensure Σ capacity ≥ Σ demand for each resource-period

❌ **Unrealistic quality scores**
- Solution: Use actual supplier data or industry benchmarks

❌ **Too many suppliers**
- Solution: Pre-filter to top suppliers or use K constraint

❌ **Forgetting to save results**
- Solution: Download Excel file immediately after each run

---

## Tips for Success

### For Small Projects (1-5 projects, 1-10 resources)
- Use epsilon-constraint method
- Set clear quality and environmental standards
- Minimize cost within those standards
- Solving time: < 5 seconds

### For Medium Projects (5-20 projects, 10-50 resources)
- Consider both methods
- Use K constraint to limit suppliers
- May need 10-60 seconds to solve
- CBC solver should work fine

### For Large Projects (20+ projects, 50+ resources)
- Simplify where possible (aggregate periods, pre-select suppliers)
- Consider Gurobi solver for faster solving
- Use tighter constraints to reduce search space
- May need minutes to solve

### Continuous Improvement
1. Keep historical data
2. Compare optimized vs. actual costs
3. Update supplier metrics based on performance
4. Refine constraints based on experience
5. Build library of scenarios

---

## Next Steps

1. **Generate Template**: `python scripts/generate_template.py`
2. **Customize with Your Data**: Edit the template Excel file
3. **Run First Optimization**: Upload and test
4. **Iterate**: Adjust parameters and re-run
5. **Implement**: Use results for procurement decisions

For technical details, see `TECHNICAL_DOCUMENTATION.md`
For API details, see `API_DOCUMENTATION.md`
For troubleshooting, see `TROUBLESHOOTING.md`
