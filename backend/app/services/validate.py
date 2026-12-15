from typing import Dict, Any, List, Tuple


class ValidationError:
    def __init__(self, sheet: str, message: str, row: int = None, column: str = None):
        self.sheet = sheet
        self.message = message
        self.row = row
        self.column = column
    
    def to_dict(self):
        return {
            'sheet': self.sheet,
            'message': self.message,
            'row': self.row,
            'column': self.column
        }


class DataValidator:
    def __init__(self, data: Dict[str, Any]):
        self.data = data
        self.errors: List[ValidationError] = []
    
    def validate(self) -> Tuple[bool, List[Dict[str, Any]]]:
        self._validate_ids()
        self._validate_references()
        self._validate_non_negative()
        self._validate_model_config()
        
        return len(self.errors) == 0, [e.to_dict() for e in self.errors]
    
    def _validate_ids(self):
        for sheet_name in ['projects', 'resources', 'suppliers', 'periods']:
            id_col = f"{sheet_name[:-1]}_id"
            ids = [item[id_col] for item in self.data[sheet_name]]
            
            if len(ids) != len(set(ids)):
                self.errors.append(ValidationError(
                    sheet=sheet_name,
                    message=f"Duplicate IDs found in {id_col}"
                ))
            
            for idx, item_id in enumerate(ids):
                if not item_id or str(item_id).strip() == '':
                    self.errors.append(ValidationError(
                        sheet=sheet_name,
                        message=f"Empty or null ID in {id_col}",
                        row=idx + 2
                    ))
    
    def _validate_references(self):
        project_ids = {item['project_id'] for item in self.data['projects']}
        resource_ids = {item['resource_id'] for item in self.data['resources']}
        supplier_ids = {item['supplier_id'] for item in self.data['suppliers']}
        period_ids = {item['period_id'] for item in self.data['periods']}
        
        for idx, demand in enumerate(self.data['demand']):
            if demand['project_id'] not in project_ids:
                self.errors.append(ValidationError(
                    sheet='demand',
                    message=f"Invalid project_id: {demand['project_id']}",
                    row=idx + 2,
                    column='project_id'
                ))
            if demand['resource_id'] not in resource_ids:
                self.errors.append(ValidationError(
                    sheet='demand',
                    message=f"Invalid resource_id: {demand['resource_id']}",
                    row=idx + 2,
                    column='resource_id'
                ))
            if demand['period_id'] not in period_ids:
                self.errors.append(ValidationError(
                    sheet='demand',
                    message=f"Invalid period_id: {demand['period_id']}",
                    row=idx + 2,
                    column='period_id'
                ))
        
        for idx, supply in enumerate(self.data['supply']):
            if supply['supplier_id'] not in supplier_ids:
                self.errors.append(ValidationError(
                    sheet='supply',
                    message=f"Invalid supplier_id: {supply['supplier_id']}",
                    row=idx + 2,
                    column='supplier_id'
                ))
            if supply['resource_id'] not in resource_ids:
                self.errors.append(ValidationError(
                    sheet='supply',
                    message=f"Invalid resource_id: {supply['resource_id']}",
                    row=idx + 2,
                    column='resource_id'
                ))
            if supply['period_id'] not in period_ids:
                self.errors.append(ValidationError(
                    sheet='supply',
                    message=f"Invalid period_id: {supply['period_id']}",
                    row=idx + 2,
                    column='period_id'
                ))
    
    def _validate_non_negative(self):
        for idx, demand in enumerate(self.data['demand']):
            if demand['demand_qty'] < 0:
                self.errors.append(ValidationError(
                    sheet='demand',
                    message=f"Negative demand_qty: {demand['demand_qty']}",
                    row=idx + 2,
                    column='demand_qty'
                ))
        
        for idx, supply in enumerate(self.data['supply']):
            if supply['capacity_qty'] < 0:
                self.errors.append(ValidationError(
                    sheet='supply',
                    message=f"Negative capacity_qty: {supply['capacity_qty']}",
                    row=idx + 2,
                    column='capacity_qty'
                ))
            if supply['unit_cost'] < 0:
                self.errors.append(ValidationError(
                    sheet='supply',
                    message=f"Negative unit_cost: {supply['unit_cost']}",
                    row=idx + 2,
                    column='unit_cost'
                ))
    
    def _validate_model_config(self):
        config = self.data.get('model_config', {})
        
        if 'objective_mode' in config:
            if config['objective_mode'] not in ['epsilon', 'weighted']:
                self.errors.append(ValidationError(
                    sheet='Model',
                    message=f"Invalid objective_mode: {config['objective_mode']}. Must be 'epsilon' or 'weighted'"
                ))
        
        if config.get('objective_mode') == 'weighted':
            required_weights = ['wC', 'wE', 'wQ', 'wS']
            missing_weights = [w for w in required_weights if w not in config]
            if missing_weights:
                self.errors.append(ValidationError(
                    sheet='Model',
                    message=f"Weighted mode requires weights: {missing_weights}"
                ))
