from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
import os
import json
import uuid
import shutil
from pathlib import Path

from app.schemas.requests import SolveRequest
from app.schemas.responses import RunCreateResponse, SolveResponse
from app.services.excel_io import ExcelReader, ExcelWriter
from app.services.validate import DataValidator
from app.services.model_builder import MILPModelBuilder
from app.services.solver import MILPSolver
from app.services.metrics import MetricsCalculator
from app.services.case_study_io import CaseStudyReader, case_study_summary, is_case_study_workbook
from app.services.case_study_model import CaseStudyOptimizer
from app.services.case_study_writer import write_case_study_results

router = APIRouter()

DATA_DIR = Path(os.getenv('DATA_DIR', './data/runs'))
DATA_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/api/runs", response_model=RunCreateResponse)
async def create_run(file: UploadFile = File(...)):
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="File must be an Excel file (.xlsx or .xls)")
    
    run_id = str(uuid.uuid4())
    run_dir = DATA_DIR / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    
    input_file = run_dir / "input.xlsx"
    
    try:
        with open(input_file, 'wb') as f:
            shutil.copyfileobj(file.file, f)
        
        if is_case_study_workbook(str(input_file)):
            data = CaseStudyReader(str(input_file)).read()
            with open(run_dir / "input.json", 'w') as f:
                json.dump(data, f, indent=2)
            return RunCreateResponse(run_id=run_id, summary=case_study_summary(data))

        reader = ExcelReader(str(input_file))
        data = reader.read()
        
        normalized_data = reader.to_normalized_dict()
        
        validator = DataValidator(normalized_data)
        is_valid, errors = validator.validate()
        
        if not is_valid:
            raise HTTPException(status_code=400, detail={
                'message': 'Validation failed',
                'errors': errors
            })
        
        with open(run_dir / "input.json", 'w') as f:
            json.dump(normalized_data, f, indent=2)
        
        summary = {
            'projects': len(normalized_data['projects']),
            'resources': len(normalized_data['resources']),
            'suppliers': len(normalized_data['suppliers']),
            'periods': len(normalized_data['periods']),
            'demand_records': len(normalized_data['demand']),
            'supply_records': len(normalized_data['supply']),
            'model_config': normalized_data.get('model_config', {})
        }
        
        return RunCreateResponse(run_id=run_id, summary=summary)
        
    except ValueError as e:
        shutil.rmtree(run_dir, ignore_errors=True)
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        shutil.rmtree(run_dir, ignore_errors=True)
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")


@router.post("/api/runs/{run_id}/solve")
async def solve_run(run_id: str, request: SolveRequest):
    run_dir = DATA_DIR / run_id
    
    if not run_dir.exists():
        raise HTTPException(status_code=404, detail="Run not found")
    
    input_file = run_dir / "input.json"
    if not input_file.exists():
        raise HTTPException(status_code=404, detail="Input data not found")
    
    try:
        with open(input_file, 'r') as f:
            data = json.load(f)

        if data.get('format') == 'case_study':
            return _solve_case_study(run_dir, data, request)
        
        config = {
            'objective_mode': request.objective_mode,
            'budget': request.budget,
            'e_max': request.e_max,
            'q_min': request.q_min,
            's_min': request.s_min,
            'k_default': request.k_default
        }
        
        if request.objective_mode == 'weighted':
            if not request.weights:
                raise HTTPException(status_code=400, detail="Weights required for weighted objective mode")
            config.update(request.weights)
        
        builder = MILPModelBuilder(data, config)
        model = builder.build()
        
        solver = MILPSolver(request.solver)
        status, obj_value, error_msg = solver.solve(model)
        
        if status == 'optimal':
            solution = solver.extract_solution(model, data)
            
            metrics_calc = MetricsCalculator(model, data, config)
            kpis = metrics_calc.calculate_kpis()
            constraint_summary = metrics_calc.calculate_constraint_summary()
            
            result = {
                'status': status,
                'objective_mode': request.objective_mode,
                'objective_value': obj_value,
                'kpis': kpis,
                'selected_suppliers': solution['selected_suppliers'],
                'flows': solution['flows'],
                'constraint_summary': constraint_summary
            }
            
            with open(run_dir / "results.json", 'w') as f:
                json.dump(result, f, indent=2)
            
            excel_writer = ExcelWriter(str(run_dir / "Results.xlsx"))
            excel_writer.write_results(result)
            
            return SolveResponse(**result).model_dump()
            
        elif status == 'infeasible':
            suggestions = solver.generate_infeasibility_suggestions(config, data)
            
            result = {
                'status': status,
                'objective_mode': request.objective_mode,
                'error_message': error_msg,
                'suggestions': suggestions
            }
            
            with open(run_dir / "results.json", 'w') as f:
                json.dump(result, f, indent=2)
            
            return SolveResponse(**result).model_dump()
            
        else:
            result = {
                'status': status,
                'objective_mode': request.objective_mode,
                'error_message': error_msg
            }
            
            with open(run_dir / "results.json", 'w') as f:
                json.dump(result, f, indent=2)
            
            return SolveResponse(**result).model_dump()
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error solving model: {str(e)}")


def _solve_case_study(run_dir: Path, data: dict, request: SolveRequest):
    config = request.model_dump(exclude={'objective_mode', 'budget', 'q_min', 's_min', 'k_default'})
    try:
        optimizer = CaseStudyOptimizer(data, config)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    result = optimizer.solve()
    with open(run_dir / "results.json", 'w') as f:
        json.dump(result, f, indent=2)
    results_file = run_dir / "Results.xlsx"
    if result['status'] == 'optimal':
        write_case_study_results(str(results_file), result)
    elif results_file.exists():
        results_file.unlink()
    return result


@router.get("/api/runs/{run_id}/download")
async def download_results(run_id: str):
    run_dir = DATA_DIR / run_id
    results_file = run_dir / "Results.xlsx"
    
    if not results_file.exists():
        raise HTTPException(status_code=404, detail="Results file not found")
    
    return FileResponse(
        path=str(results_file),
        filename="Results.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
