from pathlib import Path

import pytest

from app.services.case_study_io import CaseStudyReader, is_case_study_workbook
from app.services.case_study_model import CaseStudyOptimizer

HERE = Path(__file__).parent
WORKBOOK = HERE / 'jordan_case_study.xlsx'
WORKBOOK_TRANSIT = HERE / 'jordan_case_study_transit.xlsx'

# Published results use 139 arcs, i.e. no lead-time filtering (Section 4.8).
PUBLISHED = {'enforce_lead_time': False}


@pytest.fixture(scope='module')
def data():
    return CaseStudyReader(str(WORKBOOK)).read()


@pytest.fixture(scope='module')
def data_transit():
    return CaseStudyReader(str(WORKBOOK_TRANSIT)).read()


def test_detects_case_study_workbook():
    assert is_case_study_workbook(str(WORKBOOK))


def test_reader_maps_all_sheets(data, data_transit):
    assert len(data['projects']) == 3
    assert len(data['resources']) == 10
    assert len(data['suppliers']) == 6
    assert len(data['resource_suppliers']) == 48
    assert len(data['demand']) == 30
    assert data['suppliers'][0]['distances_km']['PRJ_01_IRBID'] == 12
    assert not data['transit_columns']
    assert data_transit['suppliers'][0]['transit_min'] == {
        'PRJ_01_IRBID': 22, 'PRJ_02_ABU_ALANDA': 108, 'PRJ_03_TLA_AL_ALI': 100}


def test_reproduces_s0_baseline(data_transit):
    r = CaseStudyOptimizer(data_transit, PUBLISHED).solve()
    assert r['status'] == 'optimal'
    assert r['feasible_arcs'] == 139
    k = r['kpis']
    assert k['total_cost'] == pytest.approx(887277.29, abs=0.05)
    assert k['material_cost'] == pytest.approx(785147.20, abs=0.05)
    assert k['transport_cost'] == pytest.approx(21630.09, abs=0.05)
    assert k['total_env'] == pytest.approx(1999866.6, abs=0.1)
    assert k['avg_quality'] == pytest.approx(0.9077, abs=1e-4)
    assert k['avg_social'] == pytest.approx(0.8615, abs=1e-4)
    assert k['local_share'] == pytest.approx(0.860, abs=1e-3)
    assert r['objective_value'] == pytest.approx(0.8164, abs=1e-4)
    transit_excluded = {(e['project_id'], e['supplier_id']) for e in r['excluded_arcs'] if 'transit' in e['reason']}
    assert transit_excluded == {('PRJ_02_ABU_ALANDA', 'SUP_01'), ('PRJ_03_TLA_AL_ALI', 'SUP_01'),
                                ('PRJ_01_IRBID', 'SUP_02'), ('PRJ_01_IRBID', 'SUP_03'), ('PRJ_01_IRBID', 'SUP_05')}


@pytest.mark.parametrize('cfg, cost, q, s, loc', [
    ({'weights': {'wC': 0.25, 'wE': 0.45, 'wQ': 0.15, 'wS': 0.15}}, 887748.79, 0.9083, 0.8618, 0.860),
    ({'weights': {'wC': 0.60, 'wE': 0.15, 'wQ': 0.15, 'wS': 0.10}}, 884933.76, 0.9042, 0.8573, 0.860),
    ({'weights': {'wC': 0.25, 'wE': 0.15, 'wQ': 0.35, 'wS': 0.25}}, 894138.04, 0.9120, 0.8653, 0.844),
    ({'rho_local': 0.5}, 887115.15, 0.9048, 0.8592, 0.883),
    ({'rho_local': 0.3}, 887439.43, 0.9107, 0.8637, 0.837),
    ({'price_adjustments': {'RES_02': 15, 'RES_01': 10}}, 925097.09, 0.9077, 0.8615, None),
    ({'price_adjustments': {'RES_02': 25, 'RES_01': 20}}, 951427.49, 0.9077, 0.8615, None),
], ids=['S1', 'S2', 'S3', 'S4', 'S5', 'P1', 'P2'])
def test_reproduces_report_scenarios(data_transit, cfg, cost, q, s, loc):
    r = CaseStudyOptimizer(data_transit, {**PUBLISHED, **cfg}).solve()
    assert r['status'] == 'optimal'
    assert r['kpis']['total_cost'] == pytest.approx(cost, abs=0.05)
    assert r['kpis']['avg_quality'] == pytest.approx(q, abs=1e-4)
    assert r['kpis']['avg_social'] == pytest.approx(s, abs=1e-4)
    if loc is not None:
        assert r['kpis']['local_share'] == pytest.approx(loc, abs=1e-3)


def test_e1_strict_carbon_cap_is_infeasible(data_transit):
    r = CaseStudyOptimizer(data_transit, {**PUBLISHED, 'e_max': 1.8e6}).solve()
    assert r['status'] == 'infeasible'
    assert r['suggestions']


def test_without_transit_columns_same_s0(data):
    r = CaseStudyOptimizer(data, PUBLISHED).solve()
    assert r['feasible_arcs'] == 139
    assert r['settings']['transit_times_available'] is False
    assert r['kpis']['total_cost'] == pytest.approx(887277.29, abs=0.05)


def test_eq_312_lead_time_rule(data_transit):
    r = CaseStudyOptimizer(data_transit, {}).solve()
    assert r['status'] == 'optimal'
    assert r['feasible_arcs'] == 130
    assert any(e['resource_id'] == 'RES_04' and e['supplier_id'] == 'SUP_05' and 'lead time' in e['reason']
               for e in r['excluded_arcs'])


def test_weights_must_sum_to_one(data):
    with pytest.raises(ValueError):
        CaseStudyOptimizer(data, {'weights': {'wC': 0.5, 'wE': 0.5, 'wQ': 0.5, 'wS': 0.5}})
