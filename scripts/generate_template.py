import pandas as pd
import sys
from pathlib import Path


def generate_template(output_path: str = "template.xlsx"):
    projects_data = [
        {'project_id': 'P1', 'project_name': 'Building A', 'region': 'North'},
        {'project_id': 'P2', 'project_name': 'Building B', 'region': 'South'},
    ]
    
    resources_data = [
        {'resource_id': 'R1', 'resource_name': 'Concrete', 'unit': 'm3'},
        {'resource_id': 'R2', 'resource_name': 'Steel', 'unit': 'ton'},
    ]
    
    suppliers_data = [
        {'supplier_id': 'S1', 'supplier_name': 'Supplier Alpha', 'location': 'City A'},
        {'supplier_id': 'S2', 'supplier_name': 'Supplier Beta', 'location': 'City B'},
        {'supplier_id': 'S3', 'supplier_name': 'Supplier Gamma', 'location': 'City C'},
    ]
    
    periods_data = [
        {'period_id': 'T1', 'period_name': 'Week 1', 'mode': 'weekly'},
        {'period_id': 'T2', 'period_name': 'Week 2', 'mode': 'weekly'},
        {'period_id': 'T3', 'period_name': 'Week 3', 'mode': 'weekly'},
    ]
    
    demand_data = [
        {'project_id': 'P1', 'resource_id': 'R1', 'period_id': 'T1', 'demand_qty': 100},
        {'project_id': 'P1', 'resource_id': 'R1', 'period_id': 'T2', 'demand_qty': 150},
        {'project_id': 'P1', 'resource_id': 'R2', 'period_id': 'T1', 'demand_qty': 50},
        {'project_id': 'P2', 'resource_id': 'R1', 'period_id': 'T2', 'demand_qty': 200},
        {'project_id': 'P2', 'resource_id': 'R2', 'period_id': 'T3', 'demand_qty': 75},
    ]
    
    supply_data = [
        {'supplier_id': 'S1', 'resource_id': 'R1', 'period_id': 'T1', 'capacity_qty': 200, 'unit_cost': 50, 'quality_q': 8, 'env_e': 3, 'social_s': 7},
        {'supplier_id': 'S1', 'resource_id': 'R1', 'period_id': 'T2', 'capacity_qty': 200, 'unit_cost': 52, 'quality_q': 8, 'env_e': 3, 'social_s': 7},
        {'supplier_id': 'S1', 'resource_id': 'R1', 'period_id': 'T3', 'capacity_qty': 200, 'unit_cost': 51, 'quality_q': 8, 'env_e': 3, 'social_s': 7},
        {'supplier_id': 'S2', 'resource_id': 'R1', 'period_id': 'T1', 'capacity_qty': 250, 'unit_cost': 48, 'quality_q': 7, 'env_e': 4, 'social_s': 6},
        {'supplier_id': 'S2', 'resource_id': 'R1', 'period_id': 'T2', 'capacity_qty': 250, 'unit_cost': 49, 'quality_q': 7, 'env_e': 4, 'social_s': 6},
        {'supplier_id': 'S2', 'resource_id': 'R1', 'period_id': 'T3', 'capacity_qty': 250, 'unit_cost': 50, 'quality_q': 7, 'env_e': 4, 'social_s': 6},
        {'supplier_id': 'S3', 'resource_id': 'R1', 'period_id': 'T1', 'capacity_qty': 150, 'unit_cost': 55, 'quality_q': 9, 'env_e': 2, 'social_s': 8},
        {'supplier_id': 'S3', 'resource_id': 'R1', 'period_id': 'T2', 'capacity_qty': 150, 'unit_cost': 56, 'quality_q': 9, 'env_e': 2, 'social_s': 8},
        {'supplier_id': 'S3', 'resource_id': 'R1', 'period_id': 'T3', 'capacity_qty': 150, 'unit_cost': 57, 'quality_q': 9, 'env_e': 2, 'social_s': 8},
        {'supplier_id': 'S1', 'resource_id': 'R2', 'period_id': 'T1', 'capacity_qty': 100, 'unit_cost': 800, 'quality_q': 8, 'env_e': 5, 'social_s': 7},
        {'supplier_id': 'S1', 'resource_id': 'R2', 'period_id': 'T2', 'capacity_qty': 100, 'unit_cost': 810, 'quality_q': 8, 'env_e': 5, 'social_s': 7},
        {'supplier_id': 'S1', 'resource_id': 'R2', 'period_id': 'T3', 'capacity_qty': 100, 'unit_cost': 805, 'quality_q': 8, 'env_e': 5, 'social_s': 7},
        {'supplier_id': 'S2', 'resource_id': 'R2', 'period_id': 'T1', 'capacity_qty': 80, 'unit_cost': 780, 'quality_q': 7, 'env_e': 6, 'social_s': 6},
        {'supplier_id': 'S2', 'resource_id': 'R2', 'period_id': 'T2', 'capacity_qty': 80, 'unit_cost': 790, 'quality_q': 7, 'env_e': 6, 'social_s': 6},
        {'supplier_id': 'S2', 'resource_id': 'R2', 'period_id': 'T3', 'capacity_qty': 80, 'unit_cost': 785, 'quality_q': 7, 'env_e': 6, 'social_s': 6},
    ]
    
    model_data = [
        {'parameter': 'objective_mode', 'value': 'epsilon'},
        {'parameter': 'Budget', 'value': 50000},
        {'parameter': 'E_max', 'value': 2000},
        {'parameter': 'Q_min', 'value': 7.5},
        {'parameter': 'S_min', 'value': 6.5},
        {'parameter': 'K_default', 'value': 2},
        {'parameter': 'wC', 'value': 1.0},
        {'parameter': 'wE', 'value': 0.5},
        {'parameter': 'wQ', 'value': 0.3},
        {'parameter': 'wS', 'value': 0.2},
    ]
    
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        pd.DataFrame(projects_data).to_excel(writer, sheet_name='Projects', index=False)
        pd.DataFrame(resources_data).to_excel(writer, sheet_name='Resources', index=False)
        pd.DataFrame(suppliers_data).to_excel(writer, sheet_name='Suppliers', index=False)
        pd.DataFrame(periods_data).to_excel(writer, sheet_name='Periods', index=False)
        pd.DataFrame(demand_data).to_excel(writer, sheet_name='Demand', index=False)
        pd.DataFrame(supply_data).to_excel(writer, sheet_name='Supply', index=False)
        pd.DataFrame(model_data).to_excel(writer, sheet_name='Model', index=False)
    
    print(f"Template generated successfully: {output_path}")
    print("\nTemplate includes:")
    print(f"  - {len(projects_data)} projects")
    print(f"  - {len(resources_data)} resources")
    print(f"  - {len(suppliers_data)} suppliers")
    print(f"  - {len(periods_data)} periods")
    print(f"  - {len(demand_data)} demand records")
    print(f"  - {len(supply_data)} supply records")
    print("\nModel configuration:")
    print("  - Default mode: epsilon-constraint")
    print("  - Budget cap: 50000")
    print("  - Environmental cap: 2000")
    print("  - Min quality: 7.5")
    print("  - Min social: 6.5")
    print("  - Max suppliers per resource: 2")


if __name__ == "__main__":
    output_file = sys.argv[1] if len(sys.argv) > 1 else "template.xlsx"
    generate_template(output_file)
