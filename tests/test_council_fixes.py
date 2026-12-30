"""Regression tests for council review fixes."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from nist_mapping_hub.engine import MappingHub, _derive_relationship
from nist_mapping_hub.oscal import CUSTOM_PROP_NS

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope='module')
def hub() -> MappingHub:
    return MappingHub()


def test_transitive_relationship_inverts_second_hop() -> None:
    assert _derive_relationship('equivalent-to', 'subset-of') == 'superset-of'
    assert _derive_relationship('equivalent-to', 'superset-of') == 'subset-of'
    assert _derive_relationship('subset-of', 'equivalent-to') == 'subset-of'
    assert _derive_relationship('subset-of', 'superset-of') == 'subset-of'
    assert _derive_relationship('superset-of', 'subset-of') == 'superset-of'
    assert _derive_relationship('subset-of', 'subset-of') == 'intersects-with'
    assert _derive_relationship('intersects-with', 'subset-of') == 'intersects-with'


def test_transitive_iso_to_171_direction(hub: MappingHub) -> None:
    derived = hub.transitive_map('iso27001-2022', 'sp800-171r3', source_control_id='A.5.18')
    match = [d for d in derived if d.via_sp800_53_id == 'ac-2' and d.target_control_id == '03.01.01']
    assert match and match[0].derived_relationship == 'superset-of'


def test_rev4_to_rev5_unchanged_entries(hub: MappingHub) -> None:
    unchanged = hub.version_diff(change_type='unchanged')
    assert len(unchanged) == 221
    assert all(e.changed_elements == 'N' for e in unchanged)
    assert all(e.changed_elements != 'N' for e in hub.version_diff(change_type='editorial'))


def test_fedramp_baselines_labelled_community_hosted(hub: MappingHub) -> None:
    fed = {k: v for k, v in hub.baselines.items() if k.startswith('fedramp-')}
    assert len(fed) == 4
    assert all(v['provenance_class'] == 'community-hosted' for v in fed.values())
    assert all(v['provenance_class'] == 'official' for k, v in hub.baselines.items() if k.startswith('sp800-53b-'))


def _walk_props(node: object) -> list[dict]:
    found: list[dict] = []
    if isinstance(node, dict):
        for k, v in node.items():
            if k == 'props' and isinstance(v, list):
                found.extend(v)
            found.extend(_walk_props(v))
    elif isinstance(node, list):
        for item in node:
            found.extend(_walk_props(item))
    return found


def test_oscal_exports_use_namespaced_props_and_object_mapping() -> None:
    files = sorted((ROOT / 'data' / 'exports' / 'oscal').glob('*.json'))
    assert len(files) == 7
    for f in files:
        mc = json.loads(f.read_text(encoding='utf-8'))['mapping-collection']
        assert isinstance(mc['mappings'], dict), f.name
        props = _walk_props(mc)
        assert props
        assert all(p.get('ns') == CUSTOM_PROP_NS for p in props), f.name


def test_oscal_sp800_171_source_ids_match_nist_catalog() -> None:
    f = ROOT / 'data' / 'exports' / 'oscal' / 'sp800-171r3-to-sp800-53r5-oscal-mapping.json'
    maps = json.loads(f.read_text(encoding='utf-8'))['mapping-collection']['mappings']['maps']
    assert all(m['sources'][0]['id-ref'].startswith('SP_800_171_') for m in maps)


def test_iso42001_a9_paraphrases_match_sister_crosswalk(hub: MappingHub) -> None:
    titles = {
        r.source_control_id: r.source_control_title
        for r in hub.records
        if r.framework_id == 'iso42001-2023'
    }
    assert titles['A.9.3'] == 'Documented goals for responsible AI use'
    assert titles['A.9.4'] == 'Operation in line with documented intended use'


def test_ai_rmf_titles_include_outcome_text(hub: MappingHub) -> None:
    titles = {r.source_control_id: r.source_control_title for r in hub.records if r.framework_id == 'ai-rmf-1.0'}
    assert titles['GOVERN_1.1'].startswith('GOVERN 1.1: ')
    assert len(titles['GOVERN_1.1']) > len('GOVERN 1.1: ')
