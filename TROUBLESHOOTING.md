# Troubleshooting Guide

## Common Issues and Solutions

### Installation Issues

#### Python Not Found

**Error:**
```
python: command not found
```

**Solution:**
1. Install Python 3.11+ from https://python.org
2. During installation, check "Add Python to PATH"
3. Restart terminal
4. Verify: `python --version`

---

#### pip Not Found

**Error:**
```
pip: command not found
```

**Solution:**
```bash
python -m pip --version
# Use: python -m pip install instead of pip install
```

---

#### CBC Solver Not Found

**Error:**
```
No executable found for solver 'cbc'
```

**Solution:**

**Windows:**
1. Download CBC from: https://github.com/coin-or/Cbc/releases
2. Extract to `C:\cbc`
3. Add `C:\cbc\bin` to system PATH
4. Restart terminal and backend
5. Verify: `cbc -v`

**Alternative:** See `INSTALL_CBC_WINDOWS.md`

---

#### Node.js/npm Not Found

**Error:**
```
npm: command not found
```

**Solution:**
1. Install Node.js 20+ from https://nodejs.org
2. Restart terminal
3. Verify: `node --version` and `npm --version`

---

### Backend Issues

#### Port 8000 Already in Use

**Error:**
```
Address already in use
```

**Solution:**

**Windows:**
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process (replace PID)
taskkill /PID <PID> /F
```

**Or:** Change port in startup command:
```bash
python -m uvicorn app.main:app --reload --port 8001
```

---

#### Module Not Found

**Error:**
```
ModuleNotFoundError: No module named 'fastapi'
```

**Solution:**
```bash
cd backend
python -m pip install -r requirements.txt
```

---

#### Import Error: Pyomo

**Error:**
```
ImportError: cannot import name 'ConcreteModel' from 'pyomo.environ'
```

**Solution:**
```bash
python -m pip install --upgrade pyomo
```

---

#### CORS Error

**Error (in browser console):**
```
Access to fetch at 'http://localhost:8000/api/runs' from origin 'http://localhost:3000' 
has been blocked by CORS policy
```

**Solution:**

1. Check backend `.env` file:
```
CORS_ORIGINS=http://localhost:3000
```

2. Restart backend server

3. Verify CORS middleware in `app/main.py`

---

### Frontend Issues

#### npm install Fails

**Error:**
```
npm ERR! code ENOENT
```

**Solution:**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

---

#### Port 3000 Already in Use

**Error:**
```
Port 3000 is already in use
```

**Solution:**

**Windows:**
```powershell
# Find and kill process
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

**Or:** Use different port:
```bash
PORT=3001 npm run dev
```

---

#### Chart.js Not Found

**Error (in browser console):**
```
Cannot find module 'chart.js'
```

**Solution:**
```bash
cd frontend
npm install chart.js
```

---

#### White Screen / No Content

**Possible Causes:**
1. Backend not running
2. Wrong API URL
3. JavaScript errors

**Solution:**
1. Check browser console for errors
2. Verify backend is running: `http://localhost:8000/health`
3. Check `nuxt.config.js` API base URL
4. Clear browser cache

---

### Excel File Issues

#### File Upload Fails

**Error:**
```
File must be an Excel file (.xlsx or .xls)
```

**Solution:**
1. Ensure file extension is `.xlsx` or `.xls`
2. File should not be corrupted
3. Try re-saving in Excel

---

#### Missing Sheet Error

**Error:**
```
Missing required sheet: Demand
```

**Solution:**
1. Excel file must have exactly these sheets:
   - Projects
   - Resources
   - Suppliers
   - Periods
   - Demand
   - Supply
   - Model (optional)

2. Sheet names are case-sensitive

3. Use template generator:
```bash
cd scripts
python generate_template.py template.xlsx
```

---

#### Missing Column Error

**Error:**
```
Sheet 'Demand' missing columns: ['demand_qty']
```

**Solution:**
1. Check column names match exactly (case-sensitive)
2. Required columns per sheet:
   - **Projects:** project_id, project_name, region
   - **Resources:** resource_id, resource_name, unit
   - **Suppliers:** supplier_id, supplier_name, location
   - **Periods:** period_id, period_name, mode
   - **Demand:** project_id, resource_id, period_id, demand_qty
   - **Supply:** supplier_id, resource_id, period_id, capacity_qty, unit_cost, quality_q, env_e, social_s

---

#### Duplicate ID Error

**Error:**
```
Duplicate IDs found in project_id
```

**Solution:**
1. Each ID must be unique within its sheet
2. Check for copy-paste errors
3. Use Find & Replace to fix duplicates

---

#### Invalid Reference Error

**Error:**
```
Invalid project_id: P999
```

**Solution:**
1. All IDs in Demand/Supply must exist in master sheets
2. Check spelling and case
3. Verify project_id 'P999' exists in Projects sheet

---

#### Negative Value Error

**Error:**
```
Negative demand_qty: -100
```

**Solution:**
1. All quantities must be ≥ 0
2. Check for data entry errors
3. Negative values not allowed for: demand_qty, capacity_qty, unit_cost

---

### Optimization Issues

#### Model Infeasible

**Error:**
```
Model is infeasible. Check constraints.
```

**Common Causes & Solutions:**

**1. Insufficient Capacity**
```
Total capacity (450) < Total demand (500)
```
**Solution:** Increase supplier capacities or add more suppliers

**2. Budget Too Low**
```
Budget (10000) insufficient. Minimum cost is 15000.
```
**Solution:** Increase budget or reduce demand

**3. Environmental Cap Too Strict**
```
Environmental cap (E_max=500) may be too strict
```
**Solution:** Increase E_max or choose suppliers with lower env_e

**4. Quality Minimum Too High**
```
Minimum quality (Q_min=9.5) may be too high
```
**Solution:** Lower Q_min or add suppliers with higher quality_q

**5. Supplier Count Too Restrictive**
```
Supplier count limit (K=1) may be too restrictive
```
**Solution:** Increase K_default

**General Debugging:**
1. Start with no constraints
2. Add constraints one by one
3. Identify which constraint causes infeasibility
4. Relax that constraint

---

#### Solver Takes Too Long

**Issue:** Optimization running for > 5 minutes

**Solutions:**

**1. Reduce Problem Size**
- Aggregate time periods (weekly → monthly)
- Pre-select top suppliers
- Reduce number of projects

**2. Tighten Constraints**
- Add budget cap
- Add environmental cap
- Limit suppliers per resource (K)

**3. Use Better Solver**
```json
{
  "solver": "gurobi"  // Faster than CBC for large problems
}
```

**4. Check Model Size**
- Variables = Projects × Resources × Suppliers × Periods
- Keep < 10,000 for CBC
- Use Gurobi for > 10,000

---

#### Unexpected Results

**Issue:** Solution doesn't make sense

**Checks:**

**1. Verify Input Data**
- Are costs realistic?
- Are capacities correct?
- Are quality scores on 0-10 scale?

**2. Check Objective Mode**
- Epsilon: Minimizes cost only
- Weighted: Balances multiple objectives

**3. Review Constraints**
- Are constraints too loose?
- Are weights appropriate (weighted mode)?

**4. Validate Solution**
- Check if demand is satisfied
- Verify capacity limits respected
- Confirm constraint compliance

---

### Results Issues

#### No Results Displayed

**Error:** Results page shows "No results found"

**Solution:**
1. Ensure optimization completed successfully
2. Check browser console for errors
3. Try refreshing the page
4. Re-run optimization

---

#### Charts Not Showing

**Issue:** Charts section is blank

**Solution:**
1. Verify Chart.js is installed:
```bash
cd frontend
npm install chart.js
```

2. Restart frontend server

3. Check browser console for errors

4. Ensure results have data (kpis, flows not null)

---

#### Download Fails

**Error:** Results.xlsx download doesn't start

**Solution:**
1. Verify optimization completed successfully
2. Check backend logs for errors
3. Ensure Results.xlsx exists in `data/runs/{run_id}/`
4. Try direct URL: `http://localhost:8000/api/runs/{run_id}/download`

---

### Performance Issues

#### Slow File Upload

**Issue:** Upload takes > 30 seconds

**Causes:**
- Very large Excel file (> 10 MB)
- Many rows in Demand/Supply sheets

**Solutions:**
1. Reduce data size
2. Remove unnecessary columns
3. Aggregate data where possible

---

#### High Memory Usage

**Issue:** Application uses > 4 GB RAM

**Causes:**
- Very large optimization problem
- Memory leak in solver

**Solutions:**
1. Reduce problem size
2. Restart application
3. Close other applications
4. Increase system RAM

---

### Deployment Issues

#### Docker Build Fails

**Error:**
```
ERROR: failed to solve: process "/bin/sh -c pip install -r requirements.txt" did not complete successfully
```

**Solution:**
1. Check Dockerfile syntax
2. Verify requirements.txt exists
3. Check internet connection
4. Try: `docker-compose build --no-cache`

---

#### Docker Container Exits

**Error:**
```
Container exited with code 1
```

**Solution:**
```bash
# Check logs
docker-compose logs backend
docker-compose logs frontend

# Common fixes:
docker-compose down
docker-compose up --build
```

---

## Diagnostic Commands

### Check Backend Health

```bash
curl http://localhost:8000/health
```

Expected: `{"status":"healthy"}`

---

### Check Frontend

```bash
curl http://localhost:3000
```

Expected: HTML response

---

### Check Solver

```bash
cbc -v
```

Expected: CBC version information

---

### Check Python Packages

```bash
python -m pip list | grep -E "fastapi|pyomo|pandas"
```

Expected: All packages listed with versions

---

### Check Node Packages

```bash
cd frontend
npm list --depth=0
```

Expected: All packages listed

---

### Test Small Instance

```bash
cd backend
pytest tests/test_small_instance.py -v
```

Expected: All tests pass

---

## Getting Help

### Before Asking for Help

1. **Check this troubleshooting guide**
2. **Review error messages carefully**
3. **Check browser console** (F12)
4. **Check backend logs**
5. **Try with template file** to isolate issue

### Information to Provide

When reporting issues, include:

1. **Error message** (full text)
2. **Steps to reproduce**
3. **System information:**
   - OS and version
   - Python version: `python --version`
   - Node version: `node --version`
   - CBC version: `cbc -v`
4. **Screenshots** (if applicable)
5. **Sample data** (if possible)

### Documentation Resources

- **User Guide:** `USER_GUIDE.md`
- **Technical Docs:** `TECHNICAL_DOCUMENTATION.md`
- **API Docs:** `API_DOCUMENTATION.md`
- **README:** `README.md`

---

## Quick Fixes Checklist

- [ ] Restart backend server
- [ ] Restart frontend server
- [ ] Clear browser cache
- [ ] Reinstall dependencies (`pip install -r requirements.txt`, `npm install`)
- [ ] Check solver is installed (`cbc -v`)
- [ ] Verify ports are not in use (8000, 3000)
- [ ] Check CORS configuration
- [ ] Try with template file
- [ ] Check file permissions
- [ ] Update to latest versions

---

## Still Having Issues?

1. **Generate fresh template:**
```bash
cd scripts
python generate_template.py test.xlsx
```

2. **Test with template:**
- Upload test.xlsx
- Run with default settings
- If this works, issue is with your data

3. **Check system requirements:**
- Python 3.11+
- Node.js 20+
- CBC solver installed
- 4+ GB RAM
- 1+ GB free disk space

4. **Reinstall from scratch:**
```bash
# Backend
cd backend
rm -rf venv
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Frontend
cd frontend
rm -rf node_modules package-lock.json
npm install
```

---

## Known Limitations

1. **No concurrent users:** File-based storage doesn't support multiple simultaneous optimizations
2. **No progress tracking:** Can't see solving progress in real-time
3. **Memory intensive:** Large problems (> 100,000 variables) may require significant RAM
4. **No authentication:** Anyone with access can use the application
5. **Local storage only:** Results stored on local filesystem

---

## Future Improvements

Planned features to address common issues:

1. Real-time solving progress
2. Better error messages with suggestions
3. Data validation preview before upload
4. Automatic constraint relaxation suggestions
5. Performance optimization for large problems
6. Cloud storage integration
7. User authentication
8. Result caching
