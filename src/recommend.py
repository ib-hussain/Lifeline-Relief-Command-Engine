"""Explainable, deterministic operational recommendation from module outputs.

This is a *logistics* recommendation, not a clinical triage ranking. The
workbook does not encode current patient severity or time-dependent truck data.
"""

def recommend(case, module_outputs):
    notes = []; recommendations = {}
    a = module_outputs.get('A'); b = module_outputs.get('B')
    c = module_outputs.get('C'); d = module_outputs.get('D')
    f = module_outputs.get('F'); h = module_outputs.get('H')
    if a:
        recommendations['load'] = {'crate_ids': a['crate_ids'], 'total_value': a['value'],
                                   'weight': a['weight'], 'capacity': a['capacity']}
        notes.append('Loaded indivisible crates maximize stored total value at the recorded integer capacity.')
    if b:
        reachable = [(int(loc), info['cost']) for loc, info in b['targets'].items() if info['status']=='reachable']
        if reachable:
            target, cost = min(reachable, key=lambda pair: (pair[1],pair[0]))
            recommendations['first_target'] = {'target_loc_id':target,'minimum_route_cost':cost,
                 'route':b['targets'][str(target)]['cheapest_path'],
                 'selection_basis':'minimum current network travel cost among three specified targets'}
        else:
            recommendations['first_target'] = None
            notes.append('All three targets are unreachable under the specified closure wave; dispatch is not recommended.')
    if c:
        recommendations['rescue_windows'] = {'staff_for_max_value':c['value_window_ids'],
                                              'total_rescue_value':c['max_value']}
    if d:
        recommendations['next_alarm_id'] = d['releases'][0]['alarm_id'] if d['releases'] else None
    if f:
        recommendations['cable_plan'] = {'road_nos': f['road_nos'], 'total_cable_cost':f['cable_total']}
    if h:
        recommendations['hard_planning_limits'] = {
          'tour': h['tour']['status'], 'cover': h['sensor_cover']['status'],
          'SAT': h['safety_3sat']['status'], 'cover_within_k':h['sensor_cover']['within_k']}
    notes.append('The workbook contains no time-varying valuations or explicit medical urgency for target selection; do not infer them.')
    return {'recommendations': recommendations, 'basis_and_limitations': notes}
