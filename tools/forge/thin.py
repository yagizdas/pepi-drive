"""Thins out the pieces of a car (car.py) until every part has no more triangles than it may.
   thin({'shell': 40000, 'seatL': 3800})      call it when all pieces are made, last thing before the car is written
One corner after another is laid onto a neighbour, the one that shows least first. A corner keeps its own normal and colour, nothing is blended: edges stay sharp and the shading stays that of the finer surface.
Paint and glass keep a corner at least every `fine` metres, otherwise dents would have nothing to bend."""
import heapq, numpy as np
import car as K

def _sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def _dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def _face(a, b, c):
    """normal, twice the area, longest side squared"""
    u = _sub(b, a); v = _sub(c, a); w = _sub(c, b); n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); l = _dot(n, n) ** .5; k = 1 / l if l > 1e-12 else 0.; return (n[0] * k, n[1] * k, n[2] * k), l, max(_dot(u, u), _dot(v, v), _dot(w, w))
def _in(p, a, b, c):
    """what of a, b and c makes up the point p, and how far outside of them it lies"""
    u = _sub(b, a); v = _sub(c, a); w = _sub(p, a); uu, uv, vv, wu, wv = _dot(u, u), _dot(u, v), _dot(v, v), _dot(w, u), _dot(w, v); d = uu * vv - uv * uv
    if abs(d) < 1e-18: return (1., 0., 0.), 9.
    s = (vv * wu - uv * wv) / d; t = (uu * wv - uv * wu) / d; q = [max(0., 1 - s - t), max(0., s), max(0., t)]; k = sum(q); return (q[0] / k, q[1] / k, q[2] / k), max(0., -s, -t, s + t - 1)


def _piece(P, N, C, U, I, fine, soft):
    """=> what is taken away, in that order: [(cost, triangles saved, point, corner for corner, those triangles)], f(how many of them) -> the piece after so many, and its triangles at first"""
    key = np.round(P / 2e-5).astype(np.int64); _, first, w = np.unique(key, axis=0, return_index=True, return_inverse=True); w = w.ravel().tolist(); X = [tuple(p) for p in P[first].tolist()]; Nn = [tuple(n) for n in N.tolist()]; Cc = [tuple(c) for c in C.tolist()]; Uu = U.tolist() if U is not None else None
    T0 = [t for t in np.asarray(I).tolist() if len({w[i] for i in t}) == 3]; T = [list(t) for t in T0]; at = [set() for _ in X]                # at: which triangles meet in a point
    for i, t in enumerate(T):
        for c in t: at[w[c]].add(i)
    F_ = [_face(*[X[w[c]] for c in t]) for t in T]; planes = [[(F_[i][0], _dot(F_[i][0], X[p])) for i in s if F_[i][1] > 1e-10] for p, s in enumerate(at)]; stamp = [0] * len(X); old = [0.] * len(X); heap = []; log = []; fine2 = fine * fine
    nbs = lambda p: {w[c] for i in at[p] for c in T[i]} - {p}
    def rim(p):
        n = {}
        for i in at[p]:
            for c in T[i]:
                if w[c] != p: n[w[c]] = n.get(w[c], 0) + 1
        return {q for q, k in n.items() if k == 1}
    edge = [rim(p) for p in range(len(X))]
    def move(p, q, np_):
        """what it costs to lay p onto q, and which corner each corner of p becomes"""
        if edge[p] and (q not in edge[p] or len(edge[p]) != 2): return None             # an open edge only gets shorter along itself
        gone = [i for i in at[p] if any(w[c] == q for c in T[i])]
        if not gone or len(np_ & nbs(q)) != len(gone): return None
        V = X[q]; O = X[p]; cost = 0.
        for f, d in planes[p]:
            e = abs(_dot(f, V) - d)
            if e > cost: cost = e
        if cost > .03: return None
        to = {}
        for i in gone: to.setdefault(next(c for c in T[i] if w[c] == p), next(c for c in T[i] if w[c] == q))
        rest = [i for i in at[p] if i not in gone]; best_ = {}
        for i in rest:
            a = next(c for c in T[i] if w[c] == p)
            if a not in to:                                             # a corner on the other side of a crease: only if q has one that looks the same way
                b = max((c for j in at[q] for c in T[j] if w[c] == q), key=lambda c: _dot(Nn[c], Nn[a]) - .2 * max(abs(x - y) for x, y in zip(Cc[c], Cc[a])))
                if _dot(Nn[b], Nn[a]) < .985 or max(abs(x - y) for x, y in zip(Cc[b], Cc[a])) > .12: return None
                to[a] = b
        for i in rest:
            t = T[i]; Y = [V if w[c] == p else X[w[c]] for c in t]; n, l, g2 = _face(*Y); n0, l0, g0 = F_[i] = _face(*[X[w[c]] for c in t])
            if l < 1e-9 or fine and g2 > fine2 and g2 > g0 * 1.02 or l / g2 < .03 and l / g2 < .6 * l0 / max(g0, 1e-12) or _dot(n, n0) < .5: return None
            M_ = [to.get(c, c) for c in t]
            lo = min(_dot(n, Nn[c]) for c in M_)
            if lo < .35 and lo < min(_dot(n0, Nn[c]) for c in t) - .05: return None
            a = next(c for c in t if w[c] == p); b, off = _in(O, *Y)
            if a not in best_ or off < best_[a][0]: best_[a] = (off, b, M_)
        d = _dot(_sub(O, V), _sub(O, V)) ** .5; more = 0.
        if edge[p]:                                                     # how far the open edge is cut short
            r = next(iter(edge[p] - {q}), None)
            if r is not None: e = _sub(V, X[r]); h = _sub(O, X[r]); l = _dot(e, e); k = _dot(h, e) / l if l > 1e-12 else 0.; h = (h[0] - e[0] * k, h[1] - e[1] * k, h[2] - e[2] * k); cost = max(cost, 1.6 * _dot(h, h) ** .5)
        for a, (off, b, M_) in best_.items():                             # the shading: what stood in the corner against what the others make of it now
            mix = lambda A: [sum(b[j] * A[M_[j]][x] for j in range(3)) for x in range(len(A[a]))]; n = mix(Nn); l = _dot(n, n) ** .5 or 1; more = max(more, soft * d * _dot(_sub((n[0] / l, n[1] / l, n[2] / l), Nn[a]), _sub((n[0] / l, n[1] / l, n[2] / l), Nn[a])) ** .5 + .02 * min(1., d / .05) * max(abs(x - y) for x, y in zip(mix(Cc), Cc[a])))
            if Uu: more = max(more, .05 * max(abs(x - y) for x, y in zip(mix(Uu), Uu[a])))
        return cost + more + .5 * old[p], to, gone
    def best(p):
        b = None; k = nbs(p)
        for q in k:
            m = move(p, q, k)
            if m and (b is None or m[0] < b[0]): b = (m[0], q)
        if b and b[0] < .03: heapq.heappush(heap, (b[0], p, stamp[p], b[1]))
    for p in range(len(X)): best(p)
    worst = 0.
    while heap:
        c, p, s, q = heapq.heappop(heap)
        if s != stamp[p]: continue
        near = nbs(p); m = move(p, q, near)
        if not m: stamp[p] += 1; continue
        _, to, gone = m; worst = max(worst, c); log.append((worst, len(gone), p, to, gone))
        for i in gone:
            for x in T[i]: at[w[x]].discard(i)
        for i in at[p]: T[i] = [to.get(x, x) for x in T[i]]; at[q].add(i)
        if len(planes[q]) < 200: planes[q] = planes[q] + planes[p]
        old[q] = max(old[q], c); at[p] = set(); stamp[p] += 1
        for r in edge[p]:
            if r != q: edge[r] = (edge[r] - {p}) | {q}; edge[q].add(r)
        edge[q].discard(p); edge[p] = set()
        for r in near:
            if at[r]: stamp[r] += 1; best(r)
    def after(n):
        t = [list(x) for x in T0]; on = [True] * len(t); h = [set() for _ in X]
        for i, x in enumerate(t):
            for c in x: h[w[c]].add(i)
        for _, _, p, to, gone in log[:n]:
            for i in gone: on[i] = False
            for i in list(h[p]):
                if on[i]:
                    t[i] = [to.get(c, c) for c in t[i]]
                    for c in t[i]: h[w[c]].add(i)
        J = np.array([x for i, x in enumerate(t) if on[i]], int).reshape(-1, 3); used, inv = np.unique(J, return_inverse=True); return P[used], N[used], C[used], U[used] if U is not None else None, inv.reshape(-1, 3)
    return log, after, len(T0)


def thin(want, fine=.24, soft=.2, far=.005, keep=lambda part, name, kind: 1.):
    """want: { part: most triangles }, but nothing moves further than `far`. keep(part, name, kind): 2 = an error there counts twice"""
    for part, most in want.items():
        L = []; have = 0
        for k, l in K.BINS.items():
            if k[0] != part: continue
            for i, (P, N, C, U, I) in enumerate(l):
                m = 2 if k[3] else 1; have += len(I) * m
                if len(I) < 9 or k[2] == 'glow': continue
                log, after, n0 = _piece(P, N, C, U, I, fine if k[2] in ('paint', 'glass') else 0, soft); have -= (len(I) - n0) * m; L.append((l, i, log, after, m, keep(*k[:3])))
        q = sorted(((c * f, j, g * m) for j, (_, _, log, _, m, f) in enumerate(L) for c, g, *_ in log)); n = [0] * len(L); was = have; off = 0.
        for c, j, g in q:
            if have <= most or c > far: break
            n[j] += 1; have -= g; off = c
        for (l, i, log, after, m, f), a in zip(L, n):
            if a: l[i] = after(a)
        print(f'  thin {part}: {was} -> {have} triangles, nothing further off than {off * 1000:.2f} mm')
