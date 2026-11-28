"""Integrated LIFELINE campaign coordinator: all nine independent decisions."""
from __future__ import annotations
from time import perf_counter
from src.decisions import inventory, routes, scheduling, queue, radio, network, chains, hard, geometry
from src.recommend import recommend

MODULES = {'A': inventory.solve, 'B': routes.solve, 'C': scheduling.solve,
           'D': queue.solve, 'E': radio.solve, 'F': network.solve,
           'G': chains.solve, 'H': hard.solve, 'I': geometry.solve}


def run_case(case, modules='ABCDEFGHI', wave=0, strict=False):
    cid = case['cases']['case_id']
    result = {'case_id': cid, 'tier': case['cases']['tier'],
              'scenario': case['cases']['scenario'], 'wave': wave, 'modules': {}}
    for key in modules:
        if key not in MODULES:
            raise ValueError(f'Unknown module: {key}')
        start = perf_counter()
        try:
            output = MODULES[key](case, wave=wave) if key in 'BF' else MODULES[key](case)
            result['modules'][key] = {'result': output, 'elapsed_seconds': round(perf_counter()-start, 6)}
        except Exception as exc:
            if strict: raise
            result['modules'][key] = {'error': f'{type(exc).__name__}: {exc}',
                                      'elapsed_seconds': round(perf_counter()-start, 6)}
    result['successful_modules'] = [k for k, v in result['modules'].items() if 'result' in v]
    result['failed_modules'] = [k for k, v in result['modules'].items() if 'error' in v]
    # Cross-module checks relate routes and active-road cable networks.
    if 'B' in result['successful_modules'] and 'F' in result['successful_modules']:
        b = result['modules']['B']['result']; f = result['modules']['F']['result']
        result['integration_checks'] = {
            'routing_and_cable_reachability_match': b['reachable_locations'] == f['reachable_locations']}
    result['operational_recommendation'] = recommend(case, {k: v['result'] for k, v in result['modules'].items() if 'result' in v})
    return result
