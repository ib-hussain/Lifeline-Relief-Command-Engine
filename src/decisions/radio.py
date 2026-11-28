"""E: KMP overlapping matching, Levenshtein traceback, and canonical Huffman codes."""
import heapq
from collections import Counter
from src.data_layer import radio_text


def kmp(text, pattern):
    if not pattern: return list(range(len(text) + 1))
    pi = [0] * len(pattern)
    for i in range(1, len(pattern)):
        j = pi[i-1]
        while j and pattern[i] != pattern[j]: j = pi[j-1]
        if pattern[i] == pattern[j]: j += 1
        pi[i] = j
    found = []; j = 0
    for i, ch in enumerate(text):
        while j and ch != pattern[j]: j = pi[j-1]
        if ch == pattern[j]: j += 1
        if j == len(pattern):
            found.append(i - len(pattern) + 1); j = pi[j-1]
    return found


def edit_distance_script(a, b):
    """Return exact Levenshtein length and an ordered edit script, O(ab) time.

    Direction bytes: 0 match/substitute (diagonal), 1 delete, 2 insert.
    Source positions refer to the ORIGINAL unedited string; operations may be
    replayed as aligned edits. Matches are included to make replay unambiguous.
    """
    n, m = len(a), len(b)
    directions = [bytearray(m+1) for _ in range(n+1)]
    for i in range(1, n+1): directions[i][0] = 1
    for j in range(1, m+1): directions[0][j] = 2
    prev = list(range(m+1))
    for i in range(1, n+1):
        cur = [i] + [0]*m
        for j in range(1, m+1):
            diag = prev[j-1] + (a[i-1] != b[j-1])
            delete = prev[j] + 1
            insert = cur[j-1] + 1
            best = min(diag, delete, insert); cur[j] = best
            directions[i][j] = 0 if diag == best else (1 if delete == best else 2)
        prev = cur
    i, j = n, m; steps = []
    while i or j:
        code = directions[i][j]
        if code == 0:
            operation = 'equal' if a[i-1] == b[j-1] else 'replace'
            steps.append({'op': operation, 'from': a[i-1], 'to': b[j-1], 'src_index': i-1, 'dst_index': j-1})
            i -= 1; j -= 1
        elif code == 1:
            steps.append({'op': 'delete', 'from': a[i-1], 'to': '', 'src_index': i-1, 'dst_index': j})
            i -= 1
        else:
            steps.append({'op': 'insert', 'from': '', 'to': b[j-1], 'src_index': i, 'dst_index': j-1})
            j -= 1
    steps.reverse()
    assert sum(x['op'] != 'equal' for x in steps) == prev[-1]
    return prev[-1], steps


def huffman_codes(text):
    freq = Counter(text)
    if not freq: return {}, 0
    heap = [(count, symbol, symbol) for symbol, count in freq.items()]
    heapq.heapify(heap)
    if len(heap) == 1:
        symbol = next(iter(freq)); return {symbol: '0'}, len(text)
    while len(heap) > 1:
        a, al, an = heapq.heappop(heap); b, bl, bn = heapq.heappop(heap)
        heapq.heappush(heap, (a+b, min(al, bl), (an, bn)))
    lengths = {}
    def visit(node, depth):
        if isinstance(node, str): lengths[node] = max(1, depth)
        else: visit(node[0], depth+1); visit(node[1], depth+1)
    visit(heap[0][2], 0)
    # Assign canonical prefix-free codewords by length then symbol.
    code, previous, out = 0, 0, {}
    for symbol, length in sorted(lengths.items(), key=lambda p: (p[1], p[0])):
        code <<= length - previous
        out[symbol] = format(code, f'0{length}b')
        code += 1; previous = length
    return out, sum(freq[s] * len(out[s]) for s in freq)


def solve(case):
    log = radio_text(case)
    matches = []
    for p in case['radio_patterns']:
        positions = kmp(log, p['pattern'])
        matches.append({'pattern_no': p['pattern_no'], 'pattern': p['pattern'],
                        'count': len(positions), 'start_positions': positions,
                        'matches_stored_claim': len(positions) == p['count']})
    report = case['radio_reports'][0]
    edit_distance, script = edit_distance_script(report['report_a'], report['report_b'])
    codes, encoded_bits = huffman_codes(log)
    fixed_bits = len(log) * max(1, (len(codes)-1).bit_length())
    return {'algorithm': 'kmp_levenshtein_huffman', 'status': 'optimal',
            'log_length': len(log), 'patterns': matches,
            'edit_distance': edit_distance, 'edit_script': script,
            'edit_bound': case['cases']['edit_bound'], 'edit_bound_respected': edit_distance <= case['cases']['edit_bound'],
            'huffman': {'codes': codes, 'encoded_bits': encoded_bits, 'fixed_width_bits': fixed_bits,
                        'savings_bits': fixed_bits - encoded_bits}}
