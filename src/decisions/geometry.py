"""I: divide-and-conquer closest Euclidean pair and explicit Karatsuba multiplication."""
import hashlib
import sys


def distance_sq(a, b):
    return (a[0]-b[0])**2 + (a[1]-b[1])**2


def closest_pair(points):
    """Points are (x, y, site_no); tie broken lexicographically by IDs."""
    if len(points) < 2: raise ValueError('Need at least two sites')
    px = sorted(points, key=lambda p: (p[0], p[1], p[2]))
    def candidate(a, b):
        return (distance_sq(a, b), tuple(sorted((a[2], b[2]))))
    def rec(sorted_x):
        n = len(sorted_x)
        if n <= 3:
            pairs = [candidate(sorted_x[i], sorted_x[j]) for i in range(n) for j in range(i+1, n)]
            return min(pairs) if pairs else (10**30, ()), sorted(sorted_x, key=lambda p: (p[1], p[0]))
        mid = n//2; midx = sorted_x[mid][0]
        left, ly = rec(sorted_x[:mid]); right, ry = rec(sorted_x[mid:])
        best = min(left, right)
        merged = []; i = j = 0
        while i < len(ly) or j < len(ry):
            if j == len(ry) or (i < len(ly) and (ly[i][1], ly[i][0]) <= (ry[j][1], ry[j][0])):
                merged.append(ly[i]); i += 1
            else: merged.append(ry[j]); j += 1
        strip = [p for p in merged if (p[0] - midx)**2 <= best[0]]
        for i, p in enumerate(strip):
            for q in strip[i+1:i+9]:
                if (q[1] - p[1])**2 > best[0]: break
                best = min(best, candidate(p, q))
        return best, merged
    return rec(px)[0]


def karatsuba(x, y, cutoff_digits=64):
    """Recursive 3-product integer multiplication; native * only at base cases."""
    if x < 0 or y < 0: raise ValueError('Nonnegative integers required')
    if x == 0 or y == 0: return 0
    bits = max(x.bit_length(), y.bit_length())
    if bits <= cutoff_digits * 3.32193: return x*y
    half = bits // 2; base = 1 << half
    a, b = divmod(x, base); c, d = divmod(y, base)
    ac = karatsuba(a, c, cutoff_digits)
    bd = karatsuba(b, d, cutoff_digits)
    middle = karatsuba(a+b, c+d, cutoff_digits) - ac - bd
    return (ac << (2*half)) + (middle << half) + bd


def solve(case):
    sites = [(p['x'], p['y'], p['site_no']) for p in case['sites']]
    distance, pair = closest_pair(sites)
    serials = [str(r['serial']).zfill(8) for r in sorted(case['crates'], key=lambda r: r['crate_id'])]
    half = len(serials) // 2
    first, second = ''.join(serials[:half]), ''.join(serials[half:])
    # Python 3.11+ limits decimal int/string conversion by default. Temporarily
    # raise the limit for legitimate long synthetic inputs, and restore it.
    previous = sys.get_int_max_str_digits() if hasattr(sys, 'get_int_max_str_digits') else 0
    if hasattr(sys, 'set_int_max_str_digits'):
        sys.set_int_max_str_digits(max(4300, len(first) + len(second) + 10))
    try:
        value = str(karatsuba(int(first), int(second)))
    finally:
        if hasattr(sys, 'set_int_max_str_digits'):
            sys.set_int_max_str_digits(previous)
    return {'algorithm': 'closest_pair_divide_conquer_and_karatsuba', 'status': 'optimal',
            'closest_pair_site_nos': list(pair), 'closest_pair_squared_distance': distance,
            'serial_construction': 'crate_id order; first floor(n/2) serials vs remaining serials',
            'operand_decimal_digits': [len(first), len(second)],
            'decimal_product': value, 'product_decimal_digits': len(value),
            'product_sha256': hashlib.sha256(value.encode('ascii')).hexdigest()}
