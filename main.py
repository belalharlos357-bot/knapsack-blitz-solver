# 0/1 knapsack exact solver: packed-field (SWAR) DP by capacity or by value,
# meet-in-the-middle for small n, Pareto frontier as a universal fallback.
# Reads the batch from the only file in /input and writes answers to /output;
# falls back to stdin/stdout when /input is absent (local testing).
import os
import sys
from bisect import bisect_right


def cap_swar(ws, vs, W, sum_v):
    # dp[c] = best value with total weight <= c, packed F bits per capacity.
    F = sum_v.bit_length() + 1
    H = 1 << (F - 1)
    ones = (1 << F) - 1
    rep = ((1 << ((W + 1) * F)) - 1) // ones
    hmask = rep * H
    full = rep * ones
    dp = 0
    sh = F - 1
    for w, v in zip(ws, vs):
        cand = ((dp + v * rep) << (w * F)) & full
        d = (dp | hmask) - cand
        mask = ((d & hmask) >> sh) * ones
        dp = cand ^ ((dp ^ cand) & mask)
    return (dp >> (W * F)) & ones


def cap_classic(ws, vs, W):
    dp = [0] * (W + 1)
    for w, v in zip(ws, vs):
        dp[w:] = [a if a >= b + v else b + v for a, b in zip(dp[w:], dp)]
    return dp[W]


def val_swar(ws, vs, W, sum_v):
    # dp[x] = min weight achieving value x (INF = W + 1), packed F bits per value.
    INF = W + 1
    F = (2 * W + 2).bit_length() + 1
    H = 1 << (F - 1)
    ones = (1 << F) - 1
    rep = ((1 << ((sum_v + 1) * F)) - 1) // ones
    hmask = rep * H
    full = rep * ones
    dp = rep * INF - INF
    sh = F - 1
    low_inf = {}
    for w, v in zip(ws, vs):
        cand = ((dp + w * rep) << (v * F)) & full
        li = low_inf.get(v)
        if li is None:
            li = INF * (((1 << (v * F)) - 1) // ones)
            low_inf[v] = li
        cand |= li
        d = (dp | hmask) - cand
        mask = ((d & hmask) >> sh) * ones
        dp = dp ^ ((dp ^ cand) & mask)
    # fields with dp <= W: compare Wrep >= dp per field
    wrep = rep * W
    d = (wrep | hmask) - dp
    g = (d & hmask) >> (F - 1)
    if g == 0:
        return 0
    return (g.bit_length() - 1) // F


def mitm(ws, vs, W):
    # subsets packed into single ints (weight << 34 | value); value sums < 2^34
    n = len(ws)
    h = n // 2
    VB = 36
    VM = (1 << VB) - 1
    LIM = (W + 1) << VB
    pairs = [0]
    for i in range(h):
        d = (ws[i] << VB) | vs[i]
        pairs += [p + d for p in pairs if p + d < LIM]
    pairs.sort()
    fw = []
    fv = []
    best = -1
    for p in pairs:
        v = p & VM
        if v > best:
            fw.append(p >> VB)
            fv.append(v)
            best = v
    pairs = [0]
    for i in range(h, n):
        d = (ws[i] << VB) | vs[i]
        pairs += [p + d for p in pairs if p + d < LIM]
    ans = fv[-1] if fv else 0
    br = bisect_right
    for p in pairs:
        j = br(fw, W - (p >> VB)) - 1
        if j >= 0:
            s = (p & VM) + fv[j]
            if s > ans:
                ans = s
    return ans


def pareto(ws, vs, W, limit=None):
    # frontier of nondominated (weight, value), weight asc, value strictly asc
    fw = [0]
    fv = [0]
    for w, v in zip(ws, vs):
        if limit is not None and len(fw) > limit:
            return None
        nf_w = []
        nf_v = []
        i = 0
        j = 0
        m = len(fw)
        best = -1
        # merge frontier with shifted frontier
        while i < m or j < m:
            if j >= m or (i < m and fw[i] <= fw[j] + w):
                cw, cv = fw[i], fv[i]
                i += 1
            else:
                cw, cv = fw[j] + w, fv[j] + v
                j += 1
            if cw > W:
                if i >= m:
                    break
                continue
            if cv > best:
                nf_w.append(cw)
                nf_v.append(cv)
                best = cv
        fw, fv = nf_w, nf_v
    return fv[-1]


def solve_case(ws_in, vs_in, W):
    ws = []
    vs = []
    sum_w = 0
    sum_v = 0
    for w, v in zip(ws_in, vs_in):
        if w <= W and v:
            ws.append(w)
            vs.append(v)
            sum_w += w
            sum_v += v
    n = len(ws)
    if n == 0:
        return 0
    if sum_w <= W:
        return sum_v
    if n == 1:
        return vs[0]
    if 20 < n <= 34:
        r = pareto(ws, vs, W, limit=4000)
        if r is not None:
            return r
        return mitm(ws, vs, W)
    # group-by-weight top-k reduction for capacity paths when n is large
    cap_ws, cap_vs = ws, vs
    if n > 400 and W <= 200000:
        groups = {}
        for w, v in zip(ws, vs):
            g = groups.get(w)
            if g is None:
                groups[w] = [v]
            else:
                g.append(v)
        cap_ws = []
        cap_vs = []
        for w, g in groups.items():
            k = W // w
            if len(g) > k:
                g.sort(reverse=True)
                del g[k:]
            cap_ws.extend([w] * len(g))
            cap_vs.extend(g)
    cn = len(cap_ws)
    # estimated costs (rough limb-op / python-op units)
    best = None
    best_cost = None
    if W * (sum_v.bit_length() + 1) <= 6000000:
        F = sum_v.bit_length() + 1
        cost = cn * (900 + (W * F // 64) * 4)
        best, best_cost = "cap_swar", cost
    if W <= 2000000:
        cost = cn * (400 + W * 45)
        if best_cost is None or cost < best_cost:
            best, best_cost = "cap_classic", cost
    if sum_v * ((2 * W + 2).bit_length() + 1) <= 6000000:
        Fv = (2 * W + 2).bit_length() + 1
        cost = n * (1200 + (sum_v * Fv // 64) * 4)
        if best_cost is None or cost < best_cost:
            best, best_cost = "val_swar", cost
    if n <= 34:
        cost = (1 << (n // 2 + 1)) * 180
        if best_cost is None or cost < best_cost:
            best, best_cost = "mitm", cost
    if best == "cap_swar":
        return cap_swar(cap_ws, cap_vs, W, sum_v)
    if best == "cap_classic":
        return cap_classic(cap_ws, cap_vs, W)
    if best == "val_swar":
        return val_swar(ws, vs, W, sum_v)
    if best == "mitm":
        return mitm(ws, vs, W)
    return pareto(ws, vs, W)


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    idx = 1
    out = []
    for _ in range(t):
        if idx + 1 >= len(nums):
            break
        n = nums[idx]
        W = nums[idx + 1]
        idx += 2
        ws = nums[idx:idx + 2 * n:2]
        vs = nums[idx + 1:idx + 2 * n:2]
        idx += 2 * n
        out.append(str(solve_case(ws, vs, W)))
    return ("\n".join(out) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    inp = None
    outp = None
    try:
        names = [x for x in os.listdir(in_dir) if x.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        inp = os.path.join(in_dir, name)
        outp = os.path.join(out_dir, name[:-3] + ".out")
    if inp is not None:
        with open(inp, "rb") as f:
            data = f.read()
        res = solve(data)
        try:
            os.makedirs(out_dir, exist_ok=True)
        except OSError:
            pass
        with open(outp, "wb") as f:
            f.write(res)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.buffer.write(solve(data))


if __name__ == "__main__":
    main()
