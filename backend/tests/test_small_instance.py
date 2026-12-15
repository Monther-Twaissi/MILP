import pytest
from app.services.model_builder import MILPModelBuilder
from app.services.solver import MILPSolver
from app.services.metrics import MetricsCalculator


@pytest.fixture
def small_instance_data():
    return {
        'projects': [
            {'project_id': 'P1', 'project_name': 'Project 1', 'region': 'North'}
        ],
        'resources': [
            {'resource_id': 'R1', 'resource_name': 'Concrete', 'unit': 'm3'}
        ],
        'suppliers': [
            {'supplier_id': 'S1', 'supplier_name': 'Supplier A', 'location': 'City A'},
            {'supplier_id': 'S2', 'supplier_name': 'Supplier B', 'location': 'City B'}
        ],
        'periods': [
            {'period_id': 'T1', 'period_name': 'Week 1', 'mode': 'weekly'}
        ],
        'demand': [
            {'project_id': 'P1', 'resource_id': 'R1', 'period_id': 'T1', 'demand_qty': 100}
        ],
        'supply': [
            {'supplier_id': 'S1', 'resource_id': 'R1', 'period_id': 'T1', 
             'capacity_qty': 150, 'unit_cost': 50, 'quality_q': 8, 'env_e': 2, 'social_s': 7},
            {'supplier_id': 'S2', 'resource_id': 'R1', 'period_id': 'T1', 
             'capacity_qty': 150, 'unit_cost': 60, 'quality_q': 9, 'env_e': 1, 'social_s': 8}
        ],
        'model_config': {}
    }


def test_epsilon_mode_optimal_solution(small_instance_data):
    config = {'objective_mode': 'epsilon'}
    
    builder = MILPModelBuilder(small_instance_data, config)
    model = builder.build()
    
    solver = MILPSolver('cbc')
    status, obj_value, error_msg = solver.solve(model)
    
    assert status == 'optimal'
    assert obj_value is not None
    assert obj_value == pytest.approx(5000.0, rel=1e-2)


def test_weighted_mode_optimal_solution(small_instance_data):
    config = {
        'objective_mode': 'weighted',
        'wC': 1.0,
        'wE': 0.5,
        'wQ': 0.0,
        'wS': 0.0
    }
    
    builder = MILPModelBuilder(small_instance_data, config)
    model = builder.build()
    
    solver = MILPSolver('cbc')
    status, obj_value, error_msg = solver.solve(model)
    
    assert status == 'optimal'
    assert obj_value is not None


def test_budget_constraint(small_instance_data):
    config = {
        'objective_mode': 'epsilon',
        'budget': 4500
    }
    
    builder = MILPModelBuilder(small_instance_data, config)
    model = builder.build()
    
    solver = MILPSolver('cbc')
    status, obj_value, error_msg = solver.solve(model)
    
    assert status == 'infeasible'


def test_solution_extraction(small_instance_data):
    config = {'objective_mode': 'epsilon'}
    
    builder = MILPModelBuilder(small_instance_data, config)
    model = builder.build()
    
    solver = MILPSolver('cbc')
    status, obj_value, error_msg = solver.solve(model)
    
    assert status == 'optimal'
    
    solution = solver.extract_solution(model, small_instance_data)
    
    assert 'selected_suppliers' in solution
    assert 'flows' in solution
    assert len(solution['flows']) > 0
    
    total_flow = sum(f['quantity'] for f in solution['flows'])
    assert total_flow >= 100


def test_kpis_calculation(small_instance_data):
    config = {'objective_mode': 'epsilon'}
    
    builder = MILPModelBuilder(small_instance_data, config)
    model = builder.build()
    
    solver = MILPSolver('cbc')
    status, obj_value, error_msg = solver.solve(model)
    
    assert status == 'optimal'
    
    metrics_calc = MetricsCalculator(model, small_instance_data, config)
    kpis = metrics_calc.calculate_kpis()
    
    assert 'total_cost' in kpis
    assert 'total_env' in kpis
    assert 'total_quality' in kpis
    assert 'total_social' in kpis
    assert 'avg_quality' in kpis
    assert 'avg_social' in kpis
    
    assert kpis['total_cost'] > 0
    assert kpis['avg_quality'] > 0
