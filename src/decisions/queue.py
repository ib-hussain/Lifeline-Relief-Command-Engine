"""D: release one available alarm per tick, priority 10 first, stable ties."""
import heapq


def solve(case):
    alarms = sorted(case['incidents'], key=lambda r: (r['tick'], r['alarm_id']))
    pending, output, i, t, max_queue, waiting = [], [], 0, 0, 0, 0
    while i < len(alarms) or pending:
        if not pending and i < len(alarms) and t < alarms[i]['tick']:
            t = alarms[i]['tick']
        while i < len(alarms) and alarms[i]['tick'] <= t:
            a = alarms[i]
            heapq.heappush(pending, (-a['priority'], a['tick'], a['alarm_id']))
            i += 1
        max_queue = max(max_queue, len(pending))
        if pending:
            negative_priority, arrival, alarm_id = heapq.heappop(pending)
            output.append({'tick': t, 'alarm_id': alarm_id, 'priority': -negative_priority,
                           'wait': t - arrival})
            waiting += t - arrival
        t += 1
    return {'algorithm': 'stable_max_priority_heap', 'status': 'optimal',
            'releases': output, 'count': len(output), 'max_pending_before_service': max_queue,
            'total_wait_ticks': waiting, 'mean_wait_ticks': waiting / len(output) if output else 0,
            'last_service_tick': output[-1]['tick'] if output else None}
