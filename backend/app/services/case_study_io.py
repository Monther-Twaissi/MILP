import re
from typing import Any, Dict, List

import pandas as pd


SHEET_SCHEMAS = {
    'projects': [
        'Project_Identifier', 'Project_Full_Name', 'Governorate_Name', 'Service_Region_Name',
        'Floors_Count', 'Apartments_Count', 'Gross_Floor_Area_Square_Meters',
        'Budget_Ceiling_Jordanian_Dinars', 'Fixed_Compliance_Cost_Jordanian_Dinars',
        'Quality_Minimum_Floor', 'Social_Safety_Minimum_Floor', 'Local_Sourcing_Minimum_Share',
    ],
    'resources': [
        'Resource_Identifier', 'Resource_Full_Name', 'Measurement_Unit_Full',
        'Unit_Weight_Lambda', 'Maximum_Suppliers_Allowed', 'Maximum_Haul_Distance_Kilometers',
        'Maximum_Lead_Time_Days', 'Maximum_Concrete_Transit_Minutes',
    ],
    'suppliers': [
        'Supplier_Identifier', 'Supplier_Full_Name', 'City_Or_Governorate', 'Service_Region_Name',
        'Quality_Index_Score', 'Social_Safety_Index_Score', 'Lead_Time_Days',
    ],
    'resource_suppliers': [
        'Resource_Identifier', 'Supplier_Identifier', 'Base_Material_Price_JOD',
        'Transport_Cost_Per_Unit_Per_Km_JOD', 'Emission_Factor_Kg_CO2e_Per_Unit',
        'Weekly_Supply_Capacity_Units',
    ],
    'demand': [
        'Project_Identifier', 'Resource_Identifier', 'Calibrated_Total_Demand_Units',
        'Weekly_Demand_20_Weeks_Units',
    ],
}

# Columns that uniquely identify each sheet role, so sheets can have any name.
SIGNATURES = {
    'projects': 'Budget_Ceiling_Jordanian_Dinars',
    'resources': 'Maximum_Haul_Distance_Kilometers',
    'suppliers': 'Quality_Index_Score',
    'resource_suppliers': 'Base_Material_Price_JOD',
    'demand': 'Calibrated_Total_Demand_Units',
}

DISTANCE_PATTERN = re.compile(r'^Distance_To_(.+)_Km$')
# Optional per-project transit times (Table 4.3 "Transit P1/P2/P3 (min)"), e.g. Transit_To_PRJ_01_Irbid_Min
TRANSIT_PATTERN = re.compile(r'^Transit_To_(.+)_Min$')

LABELS = {
    'projects': 'Projects',
    'resources': 'Resources',
    'suppliers': 'Suppliers',
    'resource_suppliers': 'Resource-Supplier offers',
    'demand': 'Demand',
}


def is_case_study_workbook(file_path: str) -> bool:
    xl = pd.ExcelFile(file_path)
    found = set()
    for name in xl.sheet_names:
        cols = set(pd.read_excel(xl, sheet_name=name, nrows=0).columns)
        for role, sig in SIGNATURES.items():
            if sig in cols:
                found.add(role)
    return len(found) >= 3


def _clean(value):
    if isinstance(value, float) and pd.isna(value):
        return None
    if hasattr(value, 'item'):
        return value.item()
    return value


def _records(df: pd.DataFrame) -> List[Dict[str, Any]]:
    df = df.dropna(how='all')
    df = df.loc[:, [c for c in df.columns if not str(c).startswith('Unnamed')]]
    return [{k: _clean(v) for k, v in row.items()} for row in df.to_dict('records')]


def _match_distance_column(project_id: str, distance_cols: List[str], pattern=DISTANCE_PATTERN) -> str:
    """Map PRJ_01_IRBID -> Distance_To_PRJ_01_Irbid_Km (case-insensitive prefix match)."""
    pid = project_id.lower()
    best = None
    for col in distance_cols:
        key = pattern.match(col).group(1).lower()
        if pid == key:
            return col
        if pid.startswith(key) or key.startswith(pid):
            best = col
        elif best is None:
            prefix = '_'.join(pid.split('_')[:2])
            if key.startswith(prefix + '_') or key == prefix:
                best = col
    return best


class CaseStudyReader:
    """Reads the Jordan three-projects case-study workbook (sheet names may be arbitrary)."""

    def __init__(self, file_path: str):
        self.file_path = file_path

    def read(self) -> Dict[str, Any]:
        xl = pd.ExcelFile(self.file_path)
        frames: Dict[str, pd.DataFrame] = {}
        sheet_names: Dict[str, str] = {}
        for name in xl.sheet_names:
            df = pd.read_excel(xl, sheet_name=name)
            for role, sig in SIGNATURES.items():
                if sig in df.columns and role not in frames:
                    frames[role] = df
                    sheet_names[role] = name

        missing_roles = [LABELS[r] for r in SHEET_SCHEMAS if r not in frames]
        if missing_roles:
            raise ValueError(
                'Workbook is missing sheet(s) for: ' + ', '.join(missing_roles)
                + '. Each sheet is detected by its columns, e.g. '
                + ', '.join(f"{LABELS[r]} -> {SIGNATURES[r]}" for r in SHEET_SCHEMAS)
            )

        for role, cols in SHEET_SCHEMAS.items():
            missing = [c for c in cols if c not in frames[role].columns]
            if missing:
                raise ValueError(
                    f"Sheet '{sheet_names[role]}' ({LABELS[role]}) is missing columns: {', '.join(missing)}"
                )

        projects = _records(frames['projects'])
        resources = _records(frames['resources'])
        suppliers = _records(frames['suppliers'])
        offers = _records(frames['resource_suppliers'])
        demand = _records(frames['demand'])

        distance_cols = [c for c in frames['suppliers'].columns if DISTANCE_PATTERN.match(str(c))]
        distance_map = {}
        for p in projects:
            col = _match_distance_column(str(p['Project_Identifier']), distance_cols)
            if col is None:
                raise ValueError(
                    f"No 'Distance_To_<project>_Km' column in the Suppliers sheet for project {p['Project_Identifier']}"
                )
            distance_map[p['Project_Identifier']] = col
        for s in suppliers:
            s['distances_km'] = {pid: s[col] for pid, col in distance_map.items()}

        transit_cols = [c for c in frames['suppliers'].columns if TRANSIT_PATTERN.match(str(c))]
        transit_map = {}
        if transit_cols:
            for p in projects:
                col = _match_distance_column(str(p['Project_Identifier']), transit_cols, TRANSIT_PATTERN)
                if col is None:
                    raise ValueError(
                        f"No 'Transit_To_<project>_Min' column in the Suppliers sheet for project {p['Project_Identifier']}"
                    )
                transit_map[p['Project_Identifier']] = col
            for s in suppliers:
                s['transit_min'] = {pid: s[col] for pid, col in transit_map.items()}

        data = {
            'format': 'case_study',
            'projects': projects,
            'resources': resources,
            'suppliers': suppliers,
            'resource_suppliers': offers,
            'demand': demand,
            'sheet_names': sheet_names,
            'distance_columns': distance_map,
            'transit_columns': transit_map,
        }
        errors = validate_case_study(data)
        if errors:
            raise ValueError('Validation failed: ' + '; '.join(errors[:20]))
        return data


def validate_case_study(data: Dict[str, Any]) -> List[str]:
    errors = []
    pids = [p['Project_Identifier'] for p in data['projects']]
    rids = [r['Resource_Identifier'] for r in data['resources']]
    sids = [s['Supplier_Identifier'] for s in data['suppliers']]
    for label, ids in (('Projects', pids), ('Resources', rids), ('Suppliers', sids)):
        if len(ids) != len(set(ids)):
            errors.append(f'Duplicate identifiers in {label}')
        if any(i is None or str(i).strip() == '' for i in ids):
            errors.append(f'Empty identifier in {label}')

    seen = set()
    for n, o in enumerate(data['resource_suppliers'], start=2):
        key = (o['Resource_Identifier'], o['Supplier_Identifier'])
        if key in seen:
            errors.append(f'Duplicate offer {key} (row {n})')
        seen.add(key)
        if o['Resource_Identifier'] not in rids:
            errors.append(f"Offer row {n}: unknown resource {o['Resource_Identifier']}")
        if o['Supplier_Identifier'] not in sids:
            errors.append(f"Offer row {n}: unknown supplier {o['Supplier_Identifier']}")
        for col in ('Base_Material_Price_JOD', 'Transport_Cost_Per_Unit_Per_Km_JOD',
                    'Emission_Factor_Kg_CO2e_Per_Unit', 'Weekly_Supply_Capacity_Units'):
            if o.get(col) is None or o[col] < 0:
                errors.append(f'Offer row {n}: {col} must be a non-negative number')

    for n, d in enumerate(data['demand'], start=2):
        if d['Project_Identifier'] not in pids:
            errors.append(f"Demand row {n}: unknown project {d['Project_Identifier']}")
        if d['Resource_Identifier'] not in rids:
            errors.append(f"Demand row {n}: unknown resource {d['Resource_Identifier']}")
        if d.get('Calibrated_Total_Demand_Units') is None or d['Calibrated_Total_Demand_Units'] < 0:
            errors.append(f'Demand row {n}: Calibrated_Total_Demand_Units must be non-negative')

    for s in data['suppliers']:
        for pid, dist in s['distances_km'].items():
            if dist is None or dist < 0:
                errors.append(f"Supplier {s['Supplier_Identifier']}: invalid distance to {pid}")
        for pid, mins in (s.get('transit_min') or {}).items():
            if mins is None or mins < 0:
                errors.append(f"Supplier {s['Supplier_Identifier']}: invalid transit time to {pid}")
    return errors


def case_study_summary(data: Dict[str, Any]) -> Dict[str, Any]:
    weeks = planning_weeks(data)
    return {
        'format': 'case_study',
        'projects': len(data['projects']),
        'resources': len(data['resources']),
        'suppliers': len(data['suppliers']),
        'periods': weeks,
        'demand_records': len(data['demand']),
        'supply_records': len(data['resource_suppliers']),
        'sheet_names': data['sheet_names'],
        'transit_times': bool(data.get('transit_columns')),
        'project_details': [
            {
                'id': p['Project_Identifier'],
                'name': p['Project_Full_Name'],
                'governorate': p['Governorate_Name'],
                'region': p['Service_Region_Name'],
                'floors': p['Floors_Count'],
                'apartments': p['Apartments_Count'],
                'gfa_m2': p['Gross_Floor_Area_Square_Meters'],
                'budget': p['Budget_Ceiling_Jordanian_Dinars'],
                'fixed_cost': p['Fixed_Compliance_Cost_Jordanian_Dinars'],
                'quality_floor': p['Quality_Minimum_Floor'],
                'social_floor': p['Social_Safety_Minimum_Floor'],
                'local_share': p['Local_Sourcing_Minimum_Share'],
            }
            for p in data['projects']
        ],
        'resource_ids': [r['Resource_Identifier'] for r in data['resources']],
        'resource_details': [
            {
                'id': r['Resource_Identifier'],
                'name': r['Resource_Full_Name'],
                'unit': r['Measurement_Unit_Full'],
                'lambda': r['Unit_Weight_Lambda'],
                'max_suppliers': r['Maximum_Suppliers_Allowed'],
                'max_haul_km': r['Maximum_Haul_Distance_Kilometers'],
                'max_lead_days': r['Maximum_Lead_Time_Days'],
                'max_transit_min': r['Maximum_Concrete_Transit_Minutes'],
            }
            for r in data['resources']
        ],
        'supplier_details': [
            {
                'id': s['Supplier_Identifier'],
                'name': s['Supplier_Full_Name'],
                'region': s['Service_Region_Name'],
                'quality': s['Quality_Index_Score'],
                'social': s['Social_Safety_Index_Score'],
                'lead_days': s['Lead_Time_Days'],
            }
            for s in data['suppliers']
        ],
    }


def planning_weeks(data: Dict[str, Any]) -> int:
    ratios = [
        d['Calibrated_Total_Demand_Units'] / d['Weekly_Demand_20_Weeks_Units']
        for d in data['demand']
        if d.get('Weekly_Demand_20_Weeks_Units')
    ]
    return int(round(max(ratios))) if ratios else 20
