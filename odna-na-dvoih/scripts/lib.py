"""Инструменты: формы через SDF, шерсть кривыми, вязаный шарф, материалы."""
import bpy, math
import numpy as np
from skimage import measure
from scipy.spatial import cKDTree

rng = np.random.default_rng(7)
A = lambda *v: np.array(v, dtype=np.float64)


def srgb(h):
    h = h.lstrip('#')
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------- SDF ----------
def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def ell(P, c, r):
    q = P - A(*c); r = A(*r)
    k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / r ** 2, axis=-1)
    return np.where(k1 > 1e-6, k0 * (k0 - 1) / np.maximum(k1, 1e-6), -r.min())


def sph(P, c, r):
    return np.linalg.norm(P - A(*c), axis=-1) - r


def cone(P, a, b, ra, rb):
    a, b = A(*a), A(*b); ab = b - a
    h = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - a - h[..., None] * ab, axis=-1) - (ra + (rb - ra) * h)


def chain(P, pts, rad, k=.05):
    d = None
    for i in range(len(pts) - 1):
        e = cone(P, pts[i], pts[i + 1], rad[i], rad[i + 1])
        d = e if d is None else smin(d, e, k)
    return d


def grad(f, P, e=2e-3):
    g = np.stack([f(P + e * np.eye(3)[i]) - f(P - e * np.eye(3)[i]) for i in range(3)], -1)
    return norm(g)


def polygonize(f, lo, hi, step):
    lo, hi = A(*lo), A(*hi)
    n = np.ceil((hi - lo) / step).astype(int) + 1
    ax = [lo[i] + step * np.arange(n[i]) for i in range(3)]
    G = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    D = f(G.reshape(-1, 3)).reshape(n)
    V, F, _, _ = measure.marching_cubes(D, 0, spacing=(step,) * 3)
    return V + lo, F[:, ::-1]


def mesh_obj(name, V, F, mat, parent=None, smooth=True, colors=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(V).tolist(), [], F if isinstance(F, list) else F.tolist())
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if colors is not None:
        at = me.attributes.new('col', 'FLOAT_COLOR', 'POINT')
        at.data.foreach_set('color', np.c_[colors, np.ones(len(colors))].astype(np.float32).ravel())
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    if parent: o.parent = parent
    return o


def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent; o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    return o


# ---------- кривые ----------
def curves_obj(name, P, radius, colors, mat, parent=None):
    """P: (N,K,3); radius (N,K) ; colors (N,3)"""
    N, K, _ = P.shape
    hc = bpy.data.hair_curves.new(name)
    hc.add_curves([K] * N)
    hc.attributes['position'].data.foreach_set('vector', P.astype(np.float32).ravel())
    ra = hc.attributes.get('radius') or hc.attributes.new('radius', 'FLOAT', 'POINT')
    ra.data.foreach_set('value', radius.astype(np.float32).ravel())
    ca = hc.attributes.new('col', 'FLOAT_COLOR', 'CURVE')
    ca.data.foreach_set('color', np.c_[colors, np.ones(N)].astype(np.float32).ravel())
    hc.materials.append(mat)
    o = bpy.data.objects.new(name, hc)
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o


def sample(V, F, n):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    ar = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    i = rng.choice(len(F), n, p=ar / ar.sum())
    u, v = rng.random(n), rng.random(n)
    m = u + v > 1; u[m], v[m] = 1 - u[m], 1 - v[m]
    return a[i] + u[:, None] * (b[i] - a[i]) + v[:, None] * (c[i] - a[i])


DENS = 1.0


def fur(name, f, V, F, n, length, color, comb, mat, parent, lay=.55, clump=.55, mask=None,
        K=5, r0=.0042, per_clump=22, frizz=.10, droop=.12):
    p = sample(V, F, int(n * DENS))
    if mask is not None: p = p[mask(p)]
    N = len(p); nn = grad(f, p)
    c = comb(p); T = norm(c - (c * nn).sum(-1, keepdims=True) * nn)
    L = np.broadcast_to(length(p), (N,)) * rng.uniform(.72, 1.12, N)
    jit = rng.normal(0, 1, (N, 3)) * frizz
    d0 = norm(nn * (1 - lay) + T * lay + jit * .6)
    t = np.linspace(0, 1, K)[None, :, None]
    Lx = L[:, None, None]
    P = p[:, None] + Lx * (t * d0[:, None] + t ** 2 * (T[:, None] * .35 + A(0, 0, -1) * droop + jit[:, None]))
    if clump:
        g = rng.choice(N, max(N // per_clump, 1), replace=False)
        j = g[cKDTree(p[g]).query(p)[1]]
        ok = (np.linalg.norm(p[j] - p, axis=1) < L * 1.2)[:, None, None]
        P = P + (P[j] - P) * clump * t ** 1.4 * ok
    rad = r0 * (1 - .88 * np.linspace(0, 1, K) ** 1.5)[None] * np.ones((N, 1))
    col = np.clip(color(p) * rng.uniform(.86, 1.10, (N, 1)), 0, 1)
    return curves_obj(name, P, rad, col, mat, parent)


# ---------- вязаная лента ----------
def knit(name, path, W, T, a, b, mat, parent, col, closed=False, st=.044, amp=.013, res=9, fuzz=0, fmat=None):
    """path (n,3), W ширина, T толщина (n,3); a,b полуоси сечения (массивы n)"""
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1); s = np.r_[0, np.cumsum(seg)]
    n = int(s[-1] / st * res)
    q = np.linspace(0, s[-1], n, endpoint=not closed)
    ip = lambda X: np.stack([np.interp(q, s, X[:, i]) for i in range(3)], -1)
    P, W, T = ip(path), norm(ip(W)), norm(ip(T))
    a = np.interp(q, s, a); b = np.interp(q, s, b)
    per = 4 * a.mean() * .97 + 4 * b.mean() * .4
    wal = max(int(round(per / (st * 1.15))), 6); m = wal * res
    th = np.linspace(0, 2 * np.pi, m, endpoint=False)
    e = .62
    cx = np.sign(np.cos(th)) * np.abs(np.cos(th)) ** e; cy = np.sign(np.sin(th)) * np.abs(np.sin(th)) ** e
    per_u = np.r_[0, np.cumsum(np.hypot(np.diff(cx * a.mean()), np.diff(cy * b.mean())))]
    per_u = per_u / (per_u[-1] + np.hypot((cx[0] - cx[-1]) * a.mean(), (cy[0] - cy[-1]) * b.mean())) * wal
    X = np.abs((per_u % 1) - .5)
    U = (q / st)[:, None] + X[None] * 1.5
    h = np.sqrt(np.clip(1 - ((X - .25) / .27) ** 2, 0, 1))[None] * (.5 + .5 * np.abs(np.sin(np.pi * U)))
    nx, ny = np.cos(th) * b.mean(), np.sin(th) * a.mean(); l = np.hypot(nx, ny); nx, ny = nx / l, ny / l
    off = amp * (h - .5)
    V = P[:, None] + W[:, None] * (cx[None] * a[:, None] + nx[None] * off)[..., None] + T[:, None] * (cy[None] * b[:, None] + ny[None] * off)[..., None]
    idx = np.arange(n * m).reshape(n, m)
    rows = np.arange(n if closed else n - 1); r2 = (rows + 1) % n
    j2 = (np.arange(m) + 1) % m
    F = np.stack([idx[rows][:, :], idx[rows][:, j2], idx[r2][:, j2], idx[r2][:, :]], -1).reshape(-1, 4)
    F = F.tolist()
    if not closed:
        F += [idx[0][::-1].tolist(), idx[-1].tolist()]
    C = np.repeat(col(q / s[-1])[:, None], m, 1) * (.72 + .36 * h)[..., None]
    V = V.reshape(-1, 3); C = np.clip(C.reshape(-1, 3), 0, 1)
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    at = me.attributes.new('col', 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype(np.float32).ravel())
    me.materials.append(mat); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent
    if fuzz:
        i = rng.integers(0, len(V), int(fuzz * DENS)); c0 = P[i // m]
        nn = norm(V[i] - c0 + rng.normal(0, .02, (len(i), 3)))
        d = norm(nn + rng.normal(0, .8, (len(i), 3)))
        t = np.linspace(0, 1, 4)[None, :, None]; L = rng.uniform(.012, .035, len(i))[:, None, None]
        H = V[i][:, None] + L * (t * d[:, None] + t ** 2 * rng.normal(0, .5, (len(i), 1, 3)))
        curves_obj(name + '_fuzz', H, np.full((len(i), 4), .0013), np.clip(C[i] * 1.25, 0, 1), fmat, parent)
    return o


# ---------- материалы ----------
def _new(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links


def principled(name, color=(.8, .8, .8), rough=.5, coat=0, metal=0, sss=0, emit=None, power=0, attr=False, sheen=0, bump=None):
    m, N, L = _new(name); b = N['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .04
    b.inputs['Metallic'].default_value = metal
    b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.12, .06, .05)
    b.inputs['Sheen Weight'].default_value = sheen
    if emit is not None:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = power
    if attr:
        a = N.new('ShaderNodeAttribute'); a.attribute_name = 'col'
        L.new(a.outputs['Color'], b.inputs['Base Color'])
    if bump:
        t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = bump[0]; t.inputs['Detail'].default_value = 6
        bb = N.new('ShaderNodeBump'); bb.inputs['Strength'].default_value = bump[1]; bb.inputs['Distance'].default_value = .05
        L.new(t.outputs['Fac'], bb.inputs['Height']); L.new(bb.outputs['Normal'], b.inputs['Normal'])
    return m


def fur_mat(name, tip=1.30, root=.85, rough=.42):
    """Шерсть: волосяной шейдер + немного диффуза, чтобы светлый мех не темнел при малом числе отскоков."""
    m, N, L = _new(name); N.remove(N['Principled BSDF'])
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'col'
    h = N.new('ShaderNodeHairInfo')
    mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = root; mr.inputs['To Max'].default_value = tip
    L.new(h.outputs['Intercept'], mr.inputs['Value'])
    mx = N.new('ShaderNodeVectorMath'); mx.operation = 'SCALE'
    L.new(a.outputs['Color'], mx.inputs[0]); L.new(mr.outputs[0], mx.inputs['Scale'])
    p = N.new('ShaderNodeBsdfHairPrincipled')
    p.model = 'CHIANG'; p.parametrization = 'COLOR'
    L.new(mx.outputs[0], p.inputs['Color'])
    p.inputs['Roughness'].default_value = rough; p.inputs['Radial Roughness'].default_value = .6
    d = N.new('ShaderNodeBsdfDiffuse'); L.new(mx.outputs[0], d.inputs['Color'])
    s = N.new('ShaderNodeMixShader'); s.inputs[0].default_value = .45
    L.new(p.outputs[0], s.inputs[1]); L.new(d.outputs[0], s.inputs[2])
    L.new(s.outputs[0], N['Material Output'].inputs['Surface'])
    return m


def ramp(N, stops):
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for x, (p, c) in zip(e, stops): x.position = p; x.color = (*c, 1)
    return r


def eye_mat(name, iris, iris2):
    m, N, L = _new(name); b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeVectorMath'); nz.operation = 'NORMALIZE'
    L.new(tc.outputs['Object'], nz.inputs[0])
    dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; dt.inputs[1].default_value = (0, -1, 0)
    L.new(nz.outputs[0], dt.inputs[0])
    ac = N.new('ShaderNodeMath'); ac.operation = 'ARCCOSINE'; L.new(dt.outputs['Value'], ac.inputs[0])
    dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = math.pi / 2; L.new(ac.outputs[0], dv.inputs[0])
    dk = iris * .16; bl = A(.004, .003, .005); wh = A(.86, .85, .86)
    r = ramp(N, [(0, bl), (.335, bl), (.365, iris * .55), (.50, iris), (.62, dk), (.655, dk), (.69, wh)])
    L.new(dv.outputs[0], r.inputs[0])
    # светлая нижняя часть радужки
    sp = N.new('ShaderNodeSeparateXYZ'); L.new(nz.outputs[0], sp.inputs[0])
    lo = N.new('ShaderNodeMapRange'); lo.inputs['From Min'].default_value = .15; lo.inputs['From Max'].default_value = -.55
    L.new(sp.outputs['Z'], lo.inputs['Value'])
    ring = ramp(N, [(0, A(0, 0, 0)), (.36, A(0, 0, 0)), (.42, A(1, 1, 1)), (.57, A(1, 1, 1)), (.63, A(0, 0, 0))])
    L.new(dv.outputs[0], ring.inputs[0])
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(lo.outputs[0], mu.inputs[0]); L.new(ring.outputs[0], mu.inputs[1])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    L.new(mu.outputs[0], mx.inputs['Factor']); L.new(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*iris2, 1)
    L.new(mx.outputs[2], b.inputs['Base Color'])
    L.new(mx.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .12
    b.inputs['Roughness'].default_value = .25; b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .02
    return m


def emission(name, color, power):
    m, N, L = _new(name); N.remove(N['Principled BSDF'])
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = power
    L.new(e.outputs[0], N['Material Output'].inputs['Surface'])
    return m
