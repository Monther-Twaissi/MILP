import pandas as pd
from typing import Dict, Any
import os


class ExcelReader:
    REQUIRED_SHEETS = {
        'Projects': ['project_id', 'project_name', 'region'],
        'Resources': ['resource_id', 'resource_name', 'unit'],
        'Suppliers': ['supplier_id', 'supplier_name', 'location'],
        'Periods': ['period_id', 'period_name', 'mode'],
        'Demand': ['project_id', 'resource_id', 'period_id', 'demand_qty'],
        'Supply': ['supplier_id', 'resource_id', 'period_id', 'capacity_qty', 
                   'unit_cost', 'quality_q', 'env_e', 'social_s']
    }
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.data = {}
        
    def read(self) -> Dict[str, Any]:
        xl_file = pd.ExcelFile(self.file_path)
        
        for sheet_name, required_cols in self.REQUIRED_SHEETS.items():
            if sheet_name not in xl_file.sheet_names:
                raise ValueError(f"Missing required sheet: {sheet_name}")
            
            df = pd.read_excel(xl_file, sheet_name=sheet_name)
            
            missing_cols = set(required_cols) - set(df.columns)
            if missing_cols:
                raise ValueError(f"Sheet '{sheet_name}' missing columns: {missing_cols}")
            
            self.data[sheet_name] = df
        
        if 'Model' in xl_file.sheet_names:
            model_df = pd.read_excel(xl_file, sheet_name='Model')
            self.data['Model'] = self._parse_model_sheet(model_df)
        else:
            self.data['Model'] = {}
        
        return self.data
    
    def _parse_model_sheet(self, df: pd.DataFrame) -> Dict[str, Any]:
        model_config = {}
        
        if 'parameter' in df.columns and 'value' in df.columns:
            for _, row in df.iterrows():
                param = str(row['parameter']).strip()
                value = row['value']
                
                if pd.notna(value):
                    if param in ['objective_mode']:
                        model_config[param] = str(value).strip().lower()
                    elif param in ['Budget', 'E_max', 'Q_min', 'S_min']:
                        model_config[param] = float(value)
                    elif param in ['K_default']:
                        model_config[param] = int(value)
                    elif param in ['wC', 'wE', 'wQ', 'wS']:
                        model_config[param] = float(value)
        
        return model_config
    
    def to_normalized_dict(self) -> Dict[str, Any]:
        normalized = {
            'projects': self.data['Projects'].to_dict('records'),
            'resources': self.data['Resources'].to_dict('records'),
            'suppliers': self.data['Suppliers'].to_dict('records'),
            'periods': self.data['Periods'].to_dict('records'),
            'demand': self.data['Demand'].to_dict('records'),
            'supply': self.data['Supply'].to_dict('records'),
            'model_config': self.data.get('Model', {})
        }
        return normalized


class ExcelWriter:
    def __init__(self, output_path: str):
        self.output_path = output_path
        self.writer = None
        
    def write_results(self, results: Dict[str, Any]):
        with pd.ExcelWriter(self.output_path, engine='openpyxl') as writer:
            self._write_summary(writer, results)
            self._write_selected_suppliers(writer, results)
            self._write_flows(writer, results)
            self._write_by_project(writer, results)
            self._write_by_supplier(writer, results)
    
    def _write_summary(self, writer, results):
        summary_data = []
        
        summary_data.append(['Status', results.get('status', 'N/A')])
        summary_data.append(['Objective Mode', results.get('objective_mode', 'N/A')])
        summary_data.append(['Objective Value', results.get('objective_value', 'N/A')])
        summary_data.append(['', ''])
        summary_data.append(['KPIs', ''])
        
        if results.get('kpis'):
            kpis = results['kpis']
            summary_data.append(['Total Cost', kpis.get('total_cost', 0)])
            summary_data.append(['Total Environmental Impact', kpis.get('total_env', 0)])
            summary_data.append(['Total Quality Score', kpis.get('total_quality', 0)])
            summary_data.append(['Total Social Score', kpis.get('total_social', 0)])
            summary_data.append(['Average Quality', kpis.get('avg_quality', 0)])
            summary_data.append(['Average Social', kpis.get('avg_social', 0)])
        
        summary_data.append(['', ''])
        summary_data.append(['Constraints', ''])
        
        if results.get('constraint_summary'):
            cs = results['constraint_summary']
            if cs.get('budget_cap'):
                summary_data.append(['Budget Used / Cap', f"{cs.get('budget_used', 0)} / {cs['budget_cap']}"])
            if cs.get('env_cap'):
                summary_data.append(['Env Used / Cap', f"{cs.get('env_used', 0)} / {cs['env_cap']}"])
            if cs.get('q_min'):
                summary_data.append(['Avg Quality / Min', f"{cs.get('avg_quality', 0)} / {cs['q_min']}"])
            if cs.get('s_min'):
                summary_data.append(['Avg Social / Min', f"{cs.get('avg_social', 0)} / {cs['s_min']}"])
        
        df = pd.DataFrame(summary_data, columns=['Metric', 'Value'])
        df.to_excel(writer, sheet_name='Summary', index=False)
    
    def _write_selected_suppliers(self, writer, results):
        if results.get('selected_suppliers'):
            df = pd.DataFrame(results['selected_suppliers'])
            df.to_excel(writer, sheet_name='SelectedSuppliers', index=False)
    
    def _write_flows(self, writer, results):
        if results.get('flows'):
            df = pd.DataFrame(results['flows'])
            df.to_excel(writer, sheet_name='Flows', index=False)
    
    def _write_by_project(self, writer, results):
        if results.get('flows'):
            df = pd.DataFrame(results['flows'])
            by_project = df.groupby('project_id').agg({
                'quantity': 'sum'
            }).reset_index()
            by_project.columns = ['project_id', 'total_quantity']
            by_project.to_excel(writer, sheet_name='ByProject', index=False)
    
    def _write_by_supplier(self, writer, results):
        if results.get('flows'):
            df = pd.DataFrame(results['flows'])
            by_supplier = df.groupby('supplier_id').agg({
                'quantity': 'sum'
            }).reset_index()
            by_supplier.columns = ['supplier_id', 'total_quantity']
            by_supplier.to_excel(writer, sheet_name='BySupplier', index=False)
