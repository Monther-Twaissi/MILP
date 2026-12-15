import pytest
from app.services.validate import DataValidator


def test_valid_data():
    data = {
        'projects': [
            {'project_id': 'P1', 'project_name': 'Project 1', 'region': 'North'}
        ],
        'resources': [
            {'resource_id': 'R1', 'resource_name': 'Concrete', 'unit': 'm3'}
        ],
        'suppliers': [
            {'supplier_id': 'S1', 'supplier_name': 'Supplier 1', 'location': 'City A'}
        ],
        'periods': [
            {'period_id': 'T1', 'period_name': 'Week 1', 'mode': 'weekly'}
        ],
        'demand': [
            {'project_id': 'P1', 'resource_id': 'R1', 'period_id': 'T1', 'demand_qty': 100}
        ],
        'supply': [
            {'supplier_id': 'S1', 'resource_id': 'R1', 'period_id': 'T1', 
             'capacity_qty': 150, 'unit_cost': 50, 'quality_q': 8, 'env_e': 2, 'social_s': 7}
        ],
        'model_config': {}
    }
    
    validator = DataValidator(data)
    is_valid, errors = validator.validate()
    
    assert is_valid
    assert len(errors) == 0


def test_duplicate_ids():
    data = {
        'projects': [
            {'project_id': 'P1', 'project_name': 'Project 1', 'region': 'North'},
            {'project_id': 'P1', 'project_name': 'Project 2', 'region': 'South'}
        ],
        'resources': [
            {'resource_id': 'R1', 'resource_name': 'Concrete', 'unit': 'm3'}
        ],
        'suppliers': [
            {'supplier_id': 'S1', 'supplier_name': 'Supplier 1', 'location': 'City A'}
        ],
        'periods': [
            {'period_id': 'T1', 'period_name': 'Week 1', 'mode': 'weekly'}
        ],
        'demand': [],
        'supply': [],
        'model_config': {}
    }
    
    validator = DataValidator(data)
    is_valid, errors = validator.validate()
    
    assert not is_valid
    assert any('Duplicate' in e['message'] for e in errors)


def test_invalid_reference():
    data = {
        'projects': [
            {'project_id': 'P1', 'project_name': 'Project 1', 'region': 'North'}
        ],
        'resources': [
            {'resource_id': 'R1', 'resource_name': 'Concrete', 'unit': 'm3'}
        ],
        'suppliers': [
            {'supplier_id': 'S1', 'supplier_name': 'Supplier 1', 'location': 'City A'}
        ],
        'periods': [
            {'period_id': 'T1', 'period_name': 'Week 1', 'mode': 'weekly'}
        ],
        'demand': [
            {'project_id': 'P999', 'resource_id': 'R1', 'period_id': 'T1', 'demand_qty': 100}
        ],
        'supply': [],
        'model_config': {}
    }
    
    validator = DataValidator(data)
    is_valid, errors = validator.validate()
    
    assert not is_valid
    assert any('Invalid project_id' in e['message'] for e in errors)


def test_negative_values():
    data = {
        'projects': [
            {'project_id': 'P1', 'project_name': 'Project 1', 'region': 'North'}
        ],
        'resources': [
            {'resource_id': 'R1', 'resource_name': 'Concrete', 'unit': 'm3'}
        ],
        'suppliers': [
            {'supplier_id': 'S1', 'supplier_name': 'Supplier 1', 'location': 'City A'}
        ],
        'periods': [
            {'period_id': 'T1', 'period_name': 'Week 1', 'mode': 'weekly'}
        ],
        'demand': [
            {'project_id': 'P1', 'resource_id': 'R1', 'period_id': 'T1', 'demand_qty': -100}
        ],
        'supply': [],
        'model_config': {}
    }
    
    validator = DataValidator(data)
    is_valid, errors = validator.validate()
    
    assert not is_valid
    assert any('Negative' in e['message'] for e in errors)


def test_invalid_objective_mode():
    data = {
        'projects': [
            {'project_id': 'P1', 'project_name': 'Project 1', 'region': 'North'}
        ],
        'resources': [
            {'resource_id': 'R1', 'resource_name': 'Concrete', 'unit': 'm3'}
        ],
        'suppliers': [
            {'supplier_id': 'S1', 'supplier_name': 'Supplier 1', 'location': 'City A'}
        ],
        'periods': [
            {'period_id': 'T1', 'period_name': 'Week 1', 'mode': 'weekly'}
        ],
        'demand': [],
        'supply': [],
        'model_config': {'objective_mode': 'invalid_mode'}
    }
    
    validator = DataValidator(data)
    is_valid, errors = validator.validate()
    
    assert not is_valid
    assert any('Invalid objective_mode' in e['message'] for e in errors)
