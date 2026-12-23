#!/usr/bin/env python3
"""Freeze plan.json for cms-drug-spending from the cms-puf lane's verified
download evidence. Controls come from tools/controls.json."""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCR = Path('/home/inason/datapond-scratch/run-20261222-fable/cms-puf')

plan_dl = {r['dataset_uuid']: r for r in json.loads((SCR / 'evidence/download_plan.json').read_text())['records']}
locks = {json.loads(l)['dataset_uuid']: json.loads(l) for l in (SCR / 'evidence/source_locks.jsonl').read_text().splitlines()}
profiles = {p['dataset_uuid']: p for p in json.loads((SCR / 'evidence/profile.json').read_text())}
dicts = {d['alias']: d for d in json.loads((SCR / 'evidence/dictionary_urls.json').read_text()) if 'error' not in d}

TABLE = {'dsd_ptb': 'part_b', 'dsd_ptd': 'part_d', 'dsd_mcd': 'medicaid'}
UNIVERSE = {
    'dsd_ptb': 'Medicare Part B fee-for-service drug claims (per HCPCS code). Different universe/denominator from part_d and medicaid; never sum across programs.',
    'dsd_ptd': 'Medicare Part D prescription drug events; gross covered drug costs NOT net of rebates/DIR (per brand x generic x manufacturer, incl. Overall roll-up rows). Different universe/denominator from part_b and medicaid; never sum across programs.',
    'dsd_mcd': 'Medicaid state drug utilization; amounts reimbursed NOT net of rebates; no beneficiary counts published (per brand x generic x manufacturer, incl. Overall roll-up rows). Different universe/denominator from part_b and part_d; never sum across programs.',
}


def main() -> None:
    files = []
    for uuid, lk in locks.items():
        r = plan_dl[uuid]
        if r['role'] not in TABLE:
            continue
        p = profiles[uuid]
        assert p['sha256'] == lk['sha256'] and p['bytes'] == lk['bytes']
        assert not p['ragged'], (uuid, p['ragged'])
        assert p['key'] and p['key']['dup_keys'] == 0, (uuid, p['key'])
        temporal = (r.get('temporal') or [{}])
        t0 = temporal[0] if isinstance(temporal, list) else {}
        alias = (r.get('dictionary_page') or '').replace('https://data.cms.gov', '')
        d = dicts.get(alias, {})
        dict_file = d['files'][0]['url'] if d.get('files') else None
        files.append({
            'role': r['role'],
            'family_title': r['family_title'],
            'title': r['title'],
            'edition': r['edition'],
            'table': TABLE[r['role']],
            'dataset_uuid': uuid,
            'url': r['url'],
            'file': lk['file'],
            'bytes': lk['bytes'],
            'sha256': lk['sha256'],
            'last_modified': lk['last_modified'],
            'retrieved_utc': lk['retrieved_utc'],
            'catalog_modified': r.get('catalog_modified'),
            'catalog_temporal_start': t0.get('startDate'),
            'catalog_temporal_end': t0.get('endDate'),
            'encoding': p['encoding'],
            'rows': p['n_rows'],
            'cols': p['n_cols'],
            'header': p['header'],
            'grain': p['key']['key'],
            'dictionary_page': r.get('dictionary_page'),
            'dictionary_file_url': dict_file,
            'landing_page': r.get('landing_page'),
            'universe_note': UNIVERSE[r['role']],
        })

    order = {'part_b': 0, 'part_d': 1, 'medicaid': 2}
    files.sort(key=lambda f: order[f['table']])
    assert len(files) == 3
    controls = json.loads((REPO / 'tools/controls.json').read_text())
    out = {
        'dataset_id': 'cms-drug-spending',
        'frozen_utc': max(f['retrieved_utc'] for f in files),
        'catalog': 'https://data.cms.gov/data.json (run-20261222-fable CMS coverage ledger)',
        'landing_page': 'https://data.cms.gov/summary-statistics-on-use-and-payments/medicare-medicaid-spending-by-drug',
        'n_files': 3,
        'total_rows': sum(f['rows'] for f in files),
        'controls': controls,
        'files': files,
    }
    (REPO / 'plan.json').write_text(json.dumps(out, indent=1) + '\n')
    print('plan.json frozen:', len(files), 'files,', out['total_rows'], 'rows')


if __name__ == '__main__':
    main()
