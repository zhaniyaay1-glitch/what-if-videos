"""Сборка стиль-кадра «Одна на двоих». Запуск: python build_scene.py out.blend [плотность меха 0..1]"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import numpy as np
import lib
from lib import *
from heart import set_heart

OUT = sys.argv[1]; lib.DENS = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

FUR = fur_mat('Шерсть'); FUZZ = fur_mat('Пух пряжи', tip=1.1, root=.9, rough=.6)
SKIN = principled('Кожа под мехом', attr=True, rough=.8)
YARN = principled('Пряжа', attr=True, rough=.85, sheen=.4)
GOLD = principled('Золото', srgb('#E39A2E'), rough=.26, metal=1)
CORD = principled('Шнурок', srgb('#5A3422'), rough=.6)
LINE = principled('Тёмная линия', srgb('#2A1416'), rough=.45)
NOSE = principled('Нос', srgb('#E8848A'), rough=.3, coat=.6, sss=.2)
TOOTH = principled('Зубы', srgb('#FFF8EC'), rough=.25, coat=.4)
GLINT = emission('Блик', (1, .98, .95), 5)
WHISK = principled('Усы', (.9, .88, .86), rough=.4)


def tube(name, pts, r, mat, parent, n=10):
    P = np.asarray(pts, float); T = norm(np.gradient(P, axis=0))
    up = A(0, -1, .01); S = norm(np.cross(T, up)); B = np.cross(T, S)
    th = np.linspace(0, 2 * np.pi, n, endpoint=False); r = np.broadcast_to(r, len(P))
    V = P[:, None] + r[:, None, None] * (np.cos(th)[None, :, None] * S[:, None] + np.sin(th)[None, :, None] * B[:, None])
    i = np.arange(len(P) * n).reshape(len(P), n); j = (np.arange(n) + 1) % n
    F = np.stack([i[:-1], i[:-1][:, j], i[1:][:, j], i[1:]], -1).reshape(-1, 4).tolist() + [i[0][::-1].tolist(), i[-1].tolist()]
    return mesh_obj(name, V.reshape(-1, 3), F, mat, parent)


def ball(name, c, r, mat, parent=None, scale=(1, 1, 1), seg=24):
    th = np.linspace(0, np.pi, seg // 2 + 1); ph = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    V = np.stack([np.outer(np.sin(th), np.cos(ph)), np.outer(np.sin(th), np.sin(ph)), np.outer(np.cos(th), np.ones(seg))], -1).reshape(-1, 3) * r
    i = np.arange(len(V)).reshape(-1, seg); j = (np.arange(seg) + 1) % seg
    F = np.stack([i[:-1], i[1:], i[1:][:, j], i[:-1][:, j]], -1).reshape(-1, 4).tolist()
    o = mesh_obj(name, V, F, mat, parent); o.location = c; o.scale = scale
    return o


def seg2(p, a, b):
    """расстояние до отрезка в плоскости (|x|, z)"""
    q = np.stack([np.abs(p[:, 0]), p[:, 2]], -1); a, b = A(*a), A(*b); ab = b - a
    h = np.clip(((q - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(q - a - h[:, None] * ab, axis=1)


def pivot(name, parent, loc, build):
    """ось вращения: дети построены в координатах parent, но крутятся вокруг loc"""
    from mathutils import Matrix
    e = empty(name, parent, loc); build(e)
    for o in bpy.data.objects:
        if o.parent == e: o.matrix_parent_inverse = Matrix.Translation(-Vector(loc))
    return e


def heart_mat(ch):
    m, N, L = lib._new(ch + '_сердце_мат'); b = N['Principled BSDF']
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35
    r = ramp(N, [(0, A(1, .035, .012)), (.5, A(1, .004, .008)), (1, A(.5, .0, .008))]); L.new(lw.outputs['Facing'], r.inputs[0])
    L.new(r.outputs[0], b.inputs['Emission Color']); b.inputs['Roughness'].default_value = .26; b.inputs['Coat Weight'].default_value = .5
    return m


def mixc(c, k, d):
    return c * (1 - k[:, None]) + np.asarray(d) * k[:, None]


def chain_tan(P, pts):
    best = np.full(len(P), 1e9); T = np.zeros((len(P), 3))
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = A(*a), A(*b); ab = b - a
        h = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); d = np.linalg.norm(P - a - h[:, None] * ab, axis=1)
        m = d < best; best[m] = d[m]; T[m] = ab / np.linalg.norm(ab)
    return T


def part(name, f, lo, hi, step, parent, color, n, length, comb, **k):
    V, F = polygonize(f, lo, hi, step)
    mesh_obj(name, V, F, SKIN, parent, colors=color(V) * .8)
    fur(name + '_мех', f, V, F, n, length, color, comb, FUR, parent, **k)


def heart_mesh():
    def h(P):
        x, y, z = P[:, 0], P[:, 1] * 1.55, P[:, 2]
        return (x ** 2 + 2.25 * y ** 2 + z ** 2 - 1) ** 3 - x ** 2 * z ** 3 - .1125 * y ** 2 * z ** 3
    return polygonize(h, (-1.4, -.8, -1.3), (1.4, .8, 1.5), .06)


def medallion(ch, y, z, lit):
    GM = principled(ch + '_оправа_мат', srgb('#E39A2E'), rough=.26, metal=1)
    e = empty(ch + '_медальон', bodies[ch], (0, y, z), (-8, 0, 0))

    def f(P):
        q = np.hypot(P[:, 0], P[:, 2])
        d = np.maximum(q - .185, np.abs(P[:, 1]) - .012) - .010
        return smin(d, np.hypot(q - .187, P[:, 1]) - .027, .012)
    V, F = polygonize(f, (-.24, -.06, -.24), (.24, .06, .24), .008); mesh_obj(ch + '_оправа', V, F, GM, e)
    for a in np.arange(16) * math.pi / 8:
        ball('бусина', (.163 * math.cos(a), -.022, .163 * math.sin(a)), .009, GM, e, seg=12)
    a = np.linspace(0, 2 * np.pi, 25); tube(ch + '_ушко', np.stack([.036 * np.cos(a), 0 * a, .238 + .036 * np.sin(a)], -1), .011, GM, e)
    V, F = heart_mesh()
    m = heart_mat(ch)
    o = mesh_obj(ch + '_сердце', V, F, m, e); o.scale = (.122,) * 3; o.location = (0, -.030, -.010)
    # шнурок к шарфу
    for s in (-1, 1):
        t = np.linspace(0, 1, 12)[:, None]
        P = A(0, y - .02, z + .262) * (1 - t) + A(s * .17, y + .02, .97) * t + A(0, -.03, 0) * np.sin(np.pi * t)
        tube(ch + '_шнурок', P, .011, CORD, bodies[ch])
    return e


def scarf(ch, body, c1, c2, side):
    th = np.linspace(0, 2 * np.pi, 160)
    for k, (r, z, a, b, tl) in enumerate([(.435, .985, .085, .062, .02), (.455, .885, .080, .060, -.03)]):
        ph = th + k
        wob = 1 + .025 * np.sin(3 * ph + k)
        P = np.stack([r * 1.03 * np.cos(th) * wob, r * np.sin(th) * wob, z + tl * np.sin(th + 1 + k) + .012 * np.sin(4 * th)], -1)
        T = np.stack([np.cos(th), np.sin(th), .25 + 0 * th], -1); W = np.stack([-.25 * np.cos(th), -.25 * np.sin(th), 1 + 0 * th], -1)
        knit(f'{ch}_шарф{k}', P, W, T, np.full(160, a), np.full(160, b), YARN, bodies[ch], lambda u: np.tile(c1, (len(u), 1)), closed=True, fuzz=4200, fmat=FUZZ)
    # свисающий конец — сбоку, чтобы не закрывать медальон
    zz = np.linspace(.92, .30, 60); xx = side * (.30 + .06 * np.linspace(0, 1, 60) + .012 * np.sin(np.linspace(0, 7, 60)))
    yy = np.array([surf_y(body, x, z) for x, z in zip(xx, np.minimum(zz, .86))]) - .085
    yy = np.minimum.accumulate(np.minimum(yy, -.40)) * .5 + np.minimum(yy, -.40) * .5
    P = np.stack([xx, yy, zz], -1); n = grad(body, np.stack([xx, yy, np.minimum(zz, .8)], -1)); n[:, 2] = 0; n = norm(n)
    W = norm(np.cross(n, A(0, 0, 1)))
    stripes = lambda u: np.where((((u > .70) & (u < .76)) | ((u > .82) & (u < .88)))[:, None], c2, c1)
    knit(f'{ch}_конец', P, W, n, np.full(60, .115), np.full(60, .036), YARN, bodies[ch], stripes, fuzz=2400, fmat=FUZZ)
    # бахрома
    m = 420; u = rng.uniform(-1, 1, m); g = np.round(u * 4) / 4
    p0 = P[-1] + W[-1] * (u * .105)[:, None] + n[-1] * rng.uniform(-.02, .02, (m, 1))
    p1 = P[-1] + W[-1] * (g * .115)[:, None] + A(0, 0, -.13) + rng.normal(0, .010, (m, 3))
    t = np.linspace(0, 1, 5)[None, :, None]
    curves_obj(f'{ch}_бахрома', p0[:, None] * (1 - t) + p1[:, None] * t + rng.normal(0, .003, (m, 5, 3)) * t, np.full((m, 5), .0045), np.tile(c1, (m, 1)) * rng.uniform(.8, 1.15, (m, 1)), FUZZ, bodies[ch])


def surf_y(f, x, z, y0=-1.4, y1=0.):
    y = np.linspace(y0, y1, 280); d = f(np.stack([np.full(280, x), y, np.full(280, z)], -1))
    i = np.argmax(d < 0)
    return y[i] if d[i] < 0 else y1


# ================= ГЕРОИ =================
CFG = dict(
    kitten=dict(
        pos=(-.80, 0, -.02), rz=15, skull=(.78, .66, .64), cheek=((.40, -.22, -.24), .34), muz=((.10, -.60, -.235), (.155, .15, .125)),
        eye=(.300, -.475, .005), er=.236, head=(0, -.05, 1.68), hrot=(3, 6, 14), lids=(64, 40, -4), lidrot=0,
        base=srgb('#F6B26B'), light=srgb('#FFF6E8'), dark=srgb('#C8722F'), blush=srgb('#F59A84'), inner=srgb('#F2A79C'),
        iris=srgb('#2F9E6A'), iris2=srgb('#B4F07C'), scarf=srgb('#1F8F8C'), scarf2=srgb('#F5E6C8'), side=-1),
    bunny=dict(
        pos=(.80, .06, -.02), rz=-15, skull=(.70, .63, .66), cheek=((.33, -.24, -.26), .32), muz=((.095, -.57, -.25), (.145, .145, .125)),
        eye=(.285, -.455, .005), er=.236, head=(0, -.05, 1.68), hrot=(6, -7, -14), lids=(66, 52, 9), lidrot=0,
        base=srgb('#E3E5F0'), light=srgb('#FFFDFD'), dark=srgb('#9DA2C2'), blush=srgb('#F2A3B4'), inner=srgb('#EDB3BE'),
        iris=srgb('#5B4BC4'), iris2=srgb('#A9C8FF'), scarf=srgb('#B8264B'), scarf2=srgb('#F7DCE0'), side=1),
)
bodies, heads, eyes = {}, {}, {}
meet = Vector((0.0, -.47, .60))

for ch, c in CFG.items():
    kit = ch == 'kitten'
    B = bodies[ch] = empty(ch, None, c['pos'], (0, 0, c['rz']))
    # ---- тело
    body = lambda P: smin(ell(P, (0, 0, .47), (.46, .42, .46)), ell(P, (0, .02, .86), (.33, .31, .34)), .2)

    def bcol(p, c=c, kit=kit):
        front = sstep(-.05, -.22, p[:, 1]) * sstep(.33, .22, np.abs(p[:, 0]) + .10 * np.sin(p[:, 2] * 9))
        col = np.tile(c['base'], (len(p), 1))
        if kit: col = mixc(col, .75 * sstep(.45, .8, np.sin(p[:, 2] * 21 + np.abs(p[:, 0]) * 5)), c['dark'])
        return mixc(col, front, c['light'])
    down = lambda p: np.tile(A(0, 0, -1), (len(p), 1)) + p * A(.6, .3, 0)
    part(ch + '_тело', body, (-.6, -.55, -.05), (.6, .55, 1.25), .03, B, bcol, 42000, lambda p: np.where(p[:, 2] > .84, .03, .085), down, lay=.6, clump=.6)
    # ---- ноги
    for s in (-1, 1):
        fl = .27 if kit else .34
        foot = lambda P, s=s: smin(ell(P, (s * .235, -.20, .12), (.165, fl, .135)), sph(P, (s * .23, .05, .2), .17), .1)
        part(ch + '_стопа', foot, (s * .235 - .25, -.65, -.05), (s * .235 + .25, .3, .42), .025, B,
             lambda p: mixc(np.tile(c['base'], (len(p), 1)), sstep(-.18, -.32, p[:, 1]), c['light']), 9000,
             lambda p: np.full(len(p), .045), lambda p: np.tile(A(0, -1, -.2), (len(p), 1)), clump=.45)
    # ---- руки
    bpy.context.view_layer.update()
    inner = B.matrix_world.inverted() @ (meet + Vector((-.05 if kit else .05, 0 if kit else -.02, 0 if kit else .055)))
    si = 1 if kit else -1
    outer_hand = (-.50, -.22, .40) if kit else (.40, -.40, .56)
    outer_elb = (-.50, -.06, .60) if kit else (.54, -.12, .56)
    for s, el, hd in ((si, (si * .50, -.20, .62), tuple(inner)), (-si, outer_elb, outer_hand)):
        pts = [(s * .31, -.04, .84), el, hd]; tip = A(*hd) + norm(A(*hd) - A(*el)) * .03
        arm = lambda P, pts=pts, tip=tip: smin(chain(P, pts, [.11, .105, .10], .06), sph(P, tip, .128), .07)
        allp = np.array(pts + [tuple(tip)])
        pivot(f"{ch}_рука_{'in' if s == si else 'out'}", B, pts[0], lambda E_: part(ch + '_рука_ч', arm, allp.min(0) - .2, allp.max(0) + .2, .025, E_,
             lambda p, tip=tip, c=c, kit=kit: mixc(mixc(np.tile(c['base'], (len(p), 1)), (.7 if kit else 0) * sstep(.4, .8, np.sin(np.linalg.norm(p - tip, axis=1) * 30)), c['dark']),
                                                   sstep(.22, .15, np.linalg.norm(p - tip, axis=1)), c['light']),
             13000, lambda p, tip=tip: .035 + .03 * sstep(.12, .3, np.linalg.norm(p - tip, axis=1)), lambda p, pts=pts: chain_tan(p, pts), clump=.5))
    # ---- хвост
    if kit:
        tp = [(-.10, .34, .22), (-.48, .50, .16), (-.80, .44, .34), (-.90, .32, .68), (-.76, .24, .95)]
        tf = lambda P: chain(P, tp, [.09, .11, .13, .13, .05], .08)
        tl = np.array(tp)
        pivot('kitten_хвост_ось', B, tp[0], lambda E_: part('kitten_хвост', tf, tl.min(0) - .2, tl.max(0) + .2, .03, E_,
             lambda p: mixc(mixc(np.tile(c['base'], (len(p), 1)), .8 * sstep(.3, .8, np.sin(p[:, 2] * 24 + p[:, 0] * 6)), c['dark']), sstep(.78, .9, p[:, 2]), c['light']),
             17000, lambda p: np.full(len(p), .15), lambda p: chain_tan(p, tp), clump=.6))
    else:
        tf = lambda P: sph(P, (.12, .46, .24), .15)
        part('bunny_хвост', tf, (-.1, .25, .05), (.35, .68, .45), .03, B, lambda p: np.tile(c['light'], (len(p), 1)), 5000, lambda p: np.full(len(p), .1), lambda p: p - A(.12, .4, .3), lay=.2)
    # ---- шарф и медальон
    scarf(ch, body, c['scarf'], c['scarf2'], c['side'])
    medallion(ch, surf_y(body, 0, .56) - .125, .555, kit)

    # ================= ГОЛОВА =================
    H = heads[ch] = empty(ch + '_голова', B, c['head'], c['hrot'])
    ex, ey, ez = c['eye']; er = c['er']; (kx, ky, kz), kr = c['cheek']; (mx, my, mz), mr = c['muz']

    def head(P, c=c, ex=ex, ey=ey, ez=ez, er=er, kx=kx, ky=ky, kz=kz, kr=kr, mx=mx, my=my, mz=mz, mr=mr):
        Q = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], -1)
        d = smin(ell(Q, (0, 0, 0), c['skull']), sph(Q, (kx, ky, kz), kr), .22)
        d = smin(d, ell(Q, (mx, my, mz), mr), .10)
        d = smin(d, sph(Q, (0, my + .06, mz - .13), .10), .10)
        return smax(d, -sph(Q, (ex, ey, ez), er * 1.0), .03)
    V, F = polygonize(head, (-1.0, -.95, -.85), (1.0, .85, .85), .03)
    ed = lambda p: np.linalg.norm(np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], -1) - A(ex, ey, ez), axis=1)

    def hcol(p, c=c, kit=kit):
        col = np.tile(c['base'], (len(p), 1)); fr = sstep(.05, -.15, p[:, 1]); x = np.abs(p[:, 0]); z = p[:, 2]
        if kit:
            st = np.minimum(np.minimum(seg2(p, (0, .34), (0, .75)), seg2(p, (.135, .42), (.19, .72))), 9)
            col = mixc(col, .85 * sstep(.055, .028, st), c['dark'])
            ck = np.minimum(seg2(p, (.60, -.02), (.95, .06)), seg2(p, (.60, -.17), (.95, -.16)))
            col = mixc(col, .8 * sstep(.045, .022, ck), c['dark'])
        else:
            col = mixc(col, .55 * sstep(.25, .6, z) * sstep(.30, .05, x), c['dark'])
        # светлая мордочка и щёки
        face = np.minimum(seg2(p, (0, -.30), (.28, -.33)), seg2(p, (0, -.2), (.0, .12)) + .13)
        col = mixc(col, fr * sstep(.27, .17, face), c['light'])
        col = mixc(col, fr * .7 * sstep(.13, .02, np.abs(np.hypot(x - ex, z - ez) - .25) + .03), c['light'])
        col = mixc(col, .65 * fr * sstep(.15, .03, np.hypot(x - .46, (z + .235) * 1.25)), c['blush'])
        # брови
        br = seg2(p, (.20, .335), (.37, .345)) if kit else seg2(p, (.15, .385), (.36, .295))
        col = mixc(col, fr * .9 * sstep(.036, .018, br), c['dark'] * .55)
        return mixc(col, sstep(er * 1.16, er * 1.02, ed(p)), srgb('#4A2A22') if kit else srgb('#3B3450'))

    def hlen(p, kit=kit):
        L = np.full(len(p), .085); x = np.abs(p[:, 0]); z = p[:, 2]
        L += (.13 if kit else .08) * sstep(.42, .68, x) * sstep(.12, -.12, z)                     # пушистые щёки
        L += (.17 if kit else .13) * sstep(.17, .05, x) * sstep(.48, .60, z) * sstep(.35, .1, p[:, 1])  # хохолок
        md = np.linalg.norm((p - A(0, my, mz)) * A(1, 1, 1.15), axis=1)
        L = np.minimum(L, .020 + .30 * np.clip(md - .19, 0, 1))
        return np.minimum(L, .010 + .55 * np.clip(ed(p) - er, 0, 1))

    def hcomb(p):
        v = p - A(0, my, mz + .10); v[:, 2] -= .15
        tuft = (sstep(.17, .05, np.abs(p[:, 0])) * sstep(.48, .60, p[:, 2]))[:, None]
        return norm(v) * (1 - tuft) + tuft * A(.25, -.9, .8)
    mesh_obj(ch + '_голова_кожа', V, F, SKIN, H, colors=hcol(V) * .8)
    fur(ch + '_голова_мех', head, V, F, 95000, hlen, hcol, hcomb, FUR, H, lay=.62, clump=.5, droop=.06,
        mask=lambda p: ed(p) > er * 1.012)
    # ---- брови
    bf = (lambda p: seg2(p, (.19, .345), (.37, .350))) if kit else (lambda p: seg2(p, (.13, .400), (.34, .315)))
    cen = V[F].mean(1); FB = F[(bf(cen) < (.017 if kit else .024)) & (cen[:, 1] < -.2)]
    fur(ch + '_брови', head, V, FB, 2600 / max(lib.DENS, .3) if lib.DENS < 1 else 2600, lambda p: np.full(len(p), .05 if kit else .065), lambda p: np.tile(c['dark'] * (.5 if kit else .42), (len(p), 1)),
        lambda p: np.stack([np.sign(p[:, 0]), 0 * p[:, 0], .35 + 0 * p[:, 0]], -1), FUR, H, lay=.75, clump=.3, r0=.005, droop=0)
    # ---- уши
    for s in (-1, 1):
        if kit:
            E = empty(f"{ch}_ухо_{'L' if s < 0 else 'R'}", H, (s * .45, .06, .40), (8, s * 24, s * -8)); fl = .42
            pts, rad = [(0, 0, 0), (0, 0, .30), (0, 0, .56)], [.27, .175, .035]
            
        else:
            flop = s == 1; fl = .42
            E = empty(f"{ch}_ухо_{'L' if s < 0 else 'R'}", H, (s * .27, .06, .50), (4, s * 8, 0))
            if flop: pts, rad = [(0, 0, 0), (.04, 0, .38), (.16, -.02, .72), (.42, -.10, .86), (.66, -.22, .66), (.72, -.30, .44)], [.12, .17, .185, .18, .15, .07]
            else: pts, rad = [(0, 0, 0), (-.02, 0, .40), (-.05, 0, .85), (-.05, 0, 1.18)], [.12, .175, .175, .055]
            
        S_ = A(1, 1 / fl, 1); ptsq = [tuple(A(*q) * S_) for q in pts]
        ipq = [tuple(A(*q) - A(0, (.55 if kit else .62) * r, 0)) for q, r in zip(ptsq, rad)]; ir = [(.80 if kit else .66) * r for r in rad]; ir[-1] = .01
        cut = lambda P, ipq=ipq, ir=ir: chain(P * S_, ipq, ir, .05)
        ear = lambda P, ptsq=ptsq, rad=rad, cut=cut: smax(chain(P * S_, ptsq, rad, .08), -cut(P), .03) * fl
        ap = np.array(pts)
        ecol = lambda p, cut=cut, c=c, kit=kit: mixc(mixc(np.tile(c['base'], (len(p), 1)), (.6 if kit else .75) * sstep(.30 if kit else .55, .55 if kit else 1.1, p[:, 2] + (0 if kit else np.clip(p[:, 0], 0, 1) * .6)), c['dark']),
                                                      sstep(.035, .012, cut(p)), c['inner'])
        part(f'{ch}_ухо', ear, ap.min(0) - .3, ap.max(0) + .3, .02, E, ecol, 14000 if kit else 21000,
             lambda p, cut=cut: np.where(cut(p) < .03, .018, .055), lambda p, pts=pts: chain_tan(p, pts), clump=.45, lay=.7)
        if kit:  # кисточки внутри уха
            n = int(900 * lib.DENS); p = np.stack([rng.uniform(-.17, .17, n), np.full(n, -.03), rng.uniform(-.02, .12, n)], -1)
            d = norm(np.stack([-p[:, 0] * 1.5 - s * .25, np.full(n, -.55), np.full(n, 1.)], -1) + rng.normal(0, .15, (n, 3))); t = np.linspace(0, 1, 5)[None, :, None]
            L = rng.uniform(.14, .28, n)[:, None, None]
            curves_obj('kitten_кисточки', p[:, None] + L * (t * d[:, None] + t ** 2 * A(0, .25, .1)), np.tile(.004 * (1 - .85 * np.linspace(0, 1, 5)), (n, 1)), np.tile(c['light'], (n, 1)), FUR, E)
    # ---- глаза
    EM = eye_mat(ch + '_глаз', c['iris'], c['iris2']); eyes[ch] = []
    up, lo, roll = c['lids']
    for s in (-1, 1):
        P0 = (s * ex, ey, ez)
        eyes[ch].append(ball(f"{ch}_глаз_{'L' if s < 0 else 'R'}", P0, er, EM, H, seg=64))
        G = empty(f"{ch}_блики_{'L' if s < 0 else 'R'}", H, P0)
        for d, r in ((A(-.34, -.86, .40), .040), (A(.30, -.90, -.30), .017)):
            d = norm(d); ball('блик', tuple(d * er * 1.012), r, GLINT, G, scale=(1, .35, 1)).rotation_euler = (0, 0, math.atan2(d[0], -d[1]))
        R = er * 1.05; al = np.radians(np.linspace(6, 174, 40))
        lc = c['base'] if kit else c['base'] * .92
        for a0, a1 in ((up, 205), (-lo, -150)):
            LD = empty(f"{ch}_веко_{'верх' if a0 > 0 else 'низ'}_{'L' if s < 0 else 'R'}", H, P0, (0, s * roll, 0))
            ph = np.radians(np.linspace(a0, a1, 24))
            V = np.stack([np.outer(np.cos(al), np.ones(24)), -np.outer(np.sin(al), np.cos(ph)), np.outer(np.sin(al), np.sin(ph))], -1) * R
            i = np.arange(960).reshape(40, 24); F = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:]], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)])
            VV = V.reshape(-1, 3); mesh_obj(f'{ch}_веко_кожа', VV, F, SKIN, LD, colors=np.tile(lc * .8, (960, 1)))
            fur(f'{ch}_веко_мех', lambda P: sph(P, (0, 0, 0), R), VV, F, 6000, lambda p: np.full(len(p), .022), lambda p, lc=lc: np.tile(lc, (len(p), 1)),
                lambda p, a=a0: np.tile(A(0, .3, 1. if a > 0 else -1.), (len(p), 1)), FUR, LD, lay=.8, clump=.2, r0=.003)
            tube(f'{ch}_контур', V[:, 0] * 1.004, (.013 if a0 > 0 else .007) * np.sin(al) ** .5, LINE, LD)
    # ---- нос, рот, усы
    ny = surf_y(head, 0, mz + .115)
    nf = lambda P: smin(smin(ell(P, (.034, 0, .012), (.043, .04, .033)), ell(P, (-.034, 0, .012), (.043, .04, .033)), .03), ell(P, (0, 0, -.022), (.030, .036, .030)), .03)
    V, F = polygonize(nf, (-.12, -.08, -.09), (.12, .08, .09), .007); o = mesh_obj(ch + '_нос', V, F, NOSE, H); o.location = (0, ny - .018, mz + .115); o.scale = (1.15,) * 3 if kit else (.95,) * 3
    zm = mz + .02 if kit else mz + .015
    pr = lambda x, z: (x, surf_y(head, x, z) - .020, z)
    tube(ch + '_рот0', [pr(0, z) for z in np.linspace(mz + .085, zm, 7)], .0085, LINE, H)
    X = np.linspace(-1, 1, 41)
    if kit: Z = zm - .062 * np.abs(np.sin(np.pi * np.abs(X) ** .9 * .80)) + .050 * sstep(.75, 1, np.abs(X)); X = X * .185
    else: Z = zm - .022 * np.abs(np.sin(np.pi * np.abs(X) * .7)) - .008 * X ** 2; X = X * .095
    U_ = np.linspace(-1, 1, 41); wd = .0105 * (1 - .5 * np.abs(U_) ** 3)
    mo = tube(ch + '_рот', [pr(x, z) for x, z in zip(X, Z)], wd, LINE, H)
    if kit: X2, Z2 = U_ * .13, zm - .030 * np.abs(np.sin(np.pi * np.abs(U_) * .75)) - .012 * U_ ** 2           # спокойный, без улыбки
    else: X2, Z2 = U_ * .165, zm - .060 * np.abs(np.sin(np.pi * np.abs(U_) ** .9 * .80)) + .050 * sstep(.75, 1, np.abs(U_))  # улыбка
    m2 = tube('_tmp', [pr(x, z) for x, z in zip(X2, Z2)], wd, LINE, H); mo.shape_key_add(name='Основа'); kb = mo.shape_key_add(name='Другой'); kb.value = 0
    for a_, b_ in zip(kb.data, m2.data.vertices): a_.co = b_.co
    bpy.data.objects.remove(m2)
    if not kit:
        for s in (-1, 1):
            tf = lambda P: np.linalg.norm(np.maximum(np.abs(P) - A(.012, .006, .024), 0), axis=1) - .012
            V, F = polygonize(tf, (-.04, -.03, -.05), (.04, .03, .05), .005); o = mesh_obj('зуб', V, F, TOOTH, H); o.location = (s * .0255, pr(0, zm - .04)[1] + .006, zm - .042)
    w = []
    for s in (-1, 1):
        for k, a in enumerate((14, 0, -14)):
            p0 = A(s * .19, surf_y(head, s * .19, mz + .03 - .035 * k) + .01, mz + .03 - .035 * k); t = np.linspace(0, 1, 7)[:, None]
            d = A(s * math.cos(math.radians(a)), -.18, math.sin(math.radians(a))); w.append(p0 + .52 * (t * d + t ** 2 * A(0, .22, -.16)))
    curves_obj(ch + '_усы', np.array(w), np.tile(.0032 * (1 - .8 * np.linspace(0, 1, 7)), (6, 1)), np.ones((6, 3)), WHISK, H)
    print(ch, round(time.time() - t0, 1), 's', flush=True)

# ---- взгляд
bpy.context.view_layer.update()
world = lambda o, p=(0, 0, 0): o.matrix_world @ Vector(p)
hk = heads['kitten']; hb = heads['bunny']
MED = bpy.data.objects['kitten_сердце']
targets = dict(kitten=world(hb, (0, -.6, -.02)), bunny=world(MED))


def look(ch, tgt, my=14, mp=12):
    for e in eyes[ch]:
        d = (heads[ch].matrix_world.inverted() @ tgt - e.location).normalized()
        yaw = np.clip(math.atan2(d.x, -d.y), -math.radians(my), math.radians(my)); pit = np.clip(math.asin(d.z), -math.radians(mp), math.radians(mp))
        e.rotation_euler = (-pit, 0, yaw)


look('kitten', targets['kitten']); look('bunny', targets['bunny'])

# ================= СЦЕНА =================
FOG = srgb('#A894CF')
cam = bpy.data.objects.new('Камера', bpy.data.cameras.new('Камера')); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -8.8, 1.95); tgt = Vector((-.02, 0, 1.72))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36; cam.data.lens = 79; cam.data.clip_end = 200
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 8.25; cam.data.dof.aperture_fstop = .55
bpy.context.view_layer.update()


def at(u, v, d):
    """точка кадра: u,v в [-1,1], d — глубина"""
    hw = 18 / cam.data.lens * d
    return cam.matrix_world @ Vector((u * hw, v * hw * 16 / 9, -d))


def foggy(name, build, start, dens, fog=FOG):
    m, N, L = lib._new(name); b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .8
    build(N, L, b)
    cd = N.new('ShaderNodeCameraData'); s = N.new('ShaderNodeMath'); s.operation = 'SUBTRACT'; s.inputs[1].default_value = start; L.new(cd.outputs['View Distance'], s.inputs[0])
    u = N.new('ShaderNodeMath'); u.operation = 'MULTIPLY'; u.inputs[1].default_value = -dens; L.new(s.outputs[0], u.inputs[0])
    e = N.new('ShaderNodeMath'); e.operation = 'EXPONENT'; L.new(u.outputs[0], e.inputs[0])
    o = N.new('ShaderNodeMath'); o.operation = 'SUBTRACT'; o.inputs[0].default_value = 1; o.use_clamp = True; L.new(e.outputs[0], o.inputs[1])
    em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*fog, 1); em.inputs[1].default_value = .75
    mx = N.new('ShaderNodeMixShader'); L.new(o.outputs[0], mx.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N['Material Output'].inputs['Surface']); return m


def snow_b(N, L, b):
    b.inputs['Base Color'].default_value = (*srgb('#CBD5EE'), 1); b.inputs['Roughness'].default_value = .55
    t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 9; t.inputs['Detail'].default_value = 8; t.inputs['Roughness'].default_value = .65
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .05
    L.new(t.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])


def tree_b(N, L, b):
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'col'; sp = N.new('ShaderNodeSeparateColor'); L.new(a.outputs['Color'], sp.inputs[0])
    t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 3.2; t.inputs['Detail'].default_value = 5
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = .9; mu.inputs[2].default_value = -.45; L.new(t.outputs['Fac'], mu.inputs[0])
    ad = N.new('ShaderNodeMath'); L.new(sp.outputs[0], ad.inputs[0]); L.new(mu.outputs[0], ad.inputs[1])
    r = ramp(N, [(0, srgb('#DCE4F8')), (.15, srgb('#D3DDF4')), (.24, srgb('#2F6A70')), (1, srgb('#153542'))]); L.new(ad.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color'])


SNOW = foggy('Снег', snow_b, 11, .055); TREE = foggy('Ели', tree_b, 9.5, .075)
hgt = lambda x, y: (.10 * np.sin(x * .9 + 1) * np.cos(y * .7) + .05 * np.sin(x * 2.3 + y * 1.7) + .03 * np.sin(x * 4.1 - y * 3.3)) * sstep(1.0, 3.0, np.hypot(x, y)) + .9 * sstep(3, 9, np.abs(x)) + .5 * sstep(5, 16, y)
gx, gy = np.meshgrid(np.sinh(np.linspace(-2.6, 2.6, 420)) * 2.1, -2 + np.sinh(np.linspace(-1.6, 3.2, 460)) * 2.9, indexing='ij'); i = np.arange(gx.size).reshape(gx.shape)
dent = sum(.05 * np.exp(-((gx - x) ** 2 + (gy + .1) ** 2) / .25) for x in (-.8, .8))
for sd in (-1, 1):  # цепочки следов к героям
    for q in range(9):
        fx = sd * (.95 + .10 * q + .012 * q * q) + sd * (.13 if q % 2 else -.13); fy = -.62 - .42 * q
        e2 = ((gx - fx) / .125) ** 2 + ((gy - fy) / .175) ** 2
        dent = dent + .085 * np.exp(-e2 ** 2) - .022 * np.exp(-(np.sqrt(e2) - 1.45) ** 2 / .06)
mesh_obj('Поляна', np.stack([gx, gy, hgt(gx, gy) - dent + .02], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), SNOW)


def pine(x, y, h, seed):
    r = np.random.default_rng(seed); V, F, C = [], [], []; tiers = 6; n = 56
    for k in range(tiers):
        z0 = h * (.12 + .80 * k / tiers); R = h * .27 * (1 - k / tiers) ** .85 + .05 * h; top = z0 + h * .30
        a = np.linspace(0, 2 * np.pi, n, endpoint=False); lob = 1 + .13 * np.sin(a * 7 + r.uniform(0, 6)) + r.normal(0, .035, n)
        b0 = len(V)
        for q in np.linspace(0, 1, 7):
            rr = R * (1 - q) ** .85 * lob ** (1 - q); zz = z0 + (top - z0) * q - .10 * R * (1 - q) ** 3 * (lob - .9) * 6
            C += [(q, q, q)] * n
            V += np.stack([rr * np.cos(a), rr * np.sin(a), zz], -1).tolist()
        for q in range(6):
            for j in range(n): F.append([b0 + q * n + j, b0 + q * n + (j + 1) % n, b0 + (q + 1) * n + (j + 1) % n, b0 + (q + 1) * n + j])
    o = mesh_obj('Ель', V, F, TREE, colors=np.array(C)); o.location = (x, y, float(hgt(np.array(x), np.array(y))) - .1); o.rotation_euler = (0, 0, r.uniform(0, 6))


r = np.random.default_rng(3); k = 0
for x, y, h in [(-3.0, 4.2, 5.2), (3.3, 5.0, 5.8), (-1.75, 8.5, 5.4), (2.0, 10, 4.6), (-4.6, 8, 7.2), (4.9, 9.5, 7.5)] + [(r.uniform(-9, 9), r.uniform(13, 26), r.uniform(4.5, 7.5)) for _ in range(26)]:
    pine(x, y, h, k); k += 1
# небо: купол с градиентом по направлению
w = bpy.data.worlds.new('Небо'); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; N.clear()
tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0])
mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -.05; mr.inputs['From Max'].default_value = .42; L.new(sp.outputs['Z'], mr.inputs['Value'])
rp = ramp(N, [(0, srgb('#F0B2A6')), (.22, srgb('#B895CF')), (.5, srgb('#5F66B4')), (1, srgb('#1E2A66'))]); L.new(mr.outputs[0], rp.inputs[0])
bg = N.new('ShaderNodeBackground'); L.new(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .50
ow = N.new('ShaderNodeOutputWorld'); L.new(bg.outputs[0], ow.inputs[0])
ball('Луна', at(.50, .66, 60), 2.0, emission('Луна', srgb('#FFEFC8'), 2.6))
STAR = emission('Звёзды', (1, .97, .9), 5)
for _ in range(60): ball('звезда', at(r.uniform(-1, 1), r.uniform(.45, 1), 70), r.uniform(.02, .045), STAR, seg=12)
FLAKE = principled('Снежинки', (.95, .96, 1), rough=.6, emit=(.8, .85, 1), power=.35)
for _ in range(120):
    d = r.uniform(6.6, 17); u, v = r.uniform(-1, 1), r.uniform(-1, 1)
    if 7 < d < 9.4 and abs(u) < .75 and -.45 < v < .5: continue
    ball('снежинка', at(u, v, d), r.uniform(.008, .020), FLAKE, seg=14)
# искры: от сердца Пуха к медальону зайчонка
SP = emission('Искры', (1, .22, .05), 5); BM = [o for o in bpy.data.objects if o.name == 'bunny_сердце'][0]
a, b = np.array(world(MED)), np.array(world(BM))
for q in np.linspace(.2, .9, 13):
    p = a * (1 - q) + b * q + A(0, -.30 * math.sin(math.pi * q) - .05, .26 * math.sin(math.pi * q)) + r.normal(0, .035, 3)
    ball('искра', tuple(p), r.uniform(.007, .017) * (1.1 - .5 * q), SP, seg=10)


def area(name, loc, size, power, color, to=(0, 0, 1.3)):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.size = size; l.color = color
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc; o.visible_camera = False
    o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o


area('Ключевой', (-3.6, -5.2, 4.6), 2.2, 300, (1, .87, .74))
area('Заполняющий', (4.2, -5.5, 2.2), 4.5, 85, (.74, .80, 1))
area('Контур слева', (-3.4, 3.6, 3.8), 1.6, 300, (.62, .74, 1), (-.7, 0, 1.6))
area('Контур справа', (3.4, 3.2, 3.9), 1.6, 330, (1, .70, .74), (.7, 0, 1.6))
def heart_light(name, loc, own):
    pl = bpy.data.lights.new(name, 'POINT'); pl.energy = 15; pl.color = (1, .36, .14); pl.shadow_soft_size = .10
    po = bpy.data.objects.new(name, pl); sc.collection.objects.link(po); po.location = loc
    if own:  # свет сердца не выжигает собственную оправу
        ex_ = bpy.data.collections.new('Без света: ' + own)
        for o in bpy.data.objects:
            if o.name in (own + '_сердце', own + '_оправа') or (o.name.startswith('бусина') and o.parent.name.startswith(own)): ex_.objects.link(o)
        po.light_linking.receiver_collection = ex_
        for q in ex_.collection_objects: q.light_linking.link_state = 'EXCLUDE'
    return po


def glow(name, loc, rad, color, power, fall=2.6, hole=0):
    m, N, L = lib._new(name); N.remove(N['Principled BSDF'])
    tc = N.new('ShaderNodeTexCoord'); ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(tc.outputs['Object'], ln.inputs[0])
    a = N.new('ShaderNodeMath'); a.operation = 'SUBTRACT'; a.use_clamp = True; a.inputs[0].default_value = 1; L.new(ln.outputs['Value'], a.inputs[1])
    b = N.new('ShaderNodeMath'); b.operation = 'POWER'; b.inputs[1].default_value = fall; L.new(a.outputs[0], b.inputs[0])
    c = N.new('ShaderNodeMath'); c.operation = 'MULTIPLY'; c.name = 'Сила'; c.inputs[1].default_value = power; L.new(b.outputs[0], c.inputs[0])
    if hole:  # не засвечивать сам предмет
        k = N.new('ShaderNodeMapRange'); k.interpolation_type = 'SMOOTHSTEP'; k.inputs['From Min'].default_value = hole * .75; k.inputs['From Max'].default_value = hole * 1.15
        L.new(ln.outputs['Value'], k.inputs['Value']); kk = N.new('ShaderNodeMath'); kk.operation = 'MULTIPLY'; L.new(c.outputs[0], kk.inputs[0]); L.new(k.outputs[0], kk.inputs[1]); c = kk
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*color, 1); L.new(c.outputs[0], e.inputs[1])
    t = N.new('ShaderNodeBsdfTransparent'); ad = N.new('ShaderNodeAddShader'); L.new(e.outputs[0], ad.inputs[0]); L.new(t.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], N['Material Output'].inputs['Surface'])
    a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    o = mesh_obj(name, np.stack([np.cos(a), np.sin(a), 0 * a], -1), [list(range(48))], m); o.location = loc; o.scale = (rad,) * 3
    o.rotation_euler = (cam.location - Vector(loc)).to_track_quat('Z', 'Y').to_euler()
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False


for ch in CFG:
    M_ = bpy.data.objects[ch + '_сердце']; heart_light(ch + '_свет', world(M_, (0, -3.4, .8)), ch)
    glow(ch + '_ореол', world(M_, (0, -1.6, 0)), .66, A(1, .16, .05), 1.1, 2.6, .27)
set_heart('kitten', 1); set_heart('bunny', 0)
# летящее сердце: на стоп-кадре спрятано
V, F = heart_mesh(); fm = heart_mat('fly'); fm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .55
fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.45, .006, .01, 1)
fo = mesh_obj('Летящее сердце', V, F, fm); fo.scale = (.10,) * 3; heart_light('fly_свет', (0, -1, 1), None); glow('fly_ореол', (0, -1, 1), .5, A(1, .16, .05), 1.3, 2.4, .27)
for n in ('Летящее сердце', 'fly_свет', 'fly_ореол'): bpy.data.objects[n].hide_render = True
glow('Ореол луны', at(.50, .66, 59), 8.5, srgb('#FFD9A8'), .55, 3.2)

s = sc.render; s.engine = 'CYCLES'; s.resolution_x, s.resolution_y = 1080, 1920; s.fps = 24
for m in bpy.data.materials:  # мелкие светящиеся предметы не считаем источниками света
    if m.name in ('Луна', 'Звёзды', 'Снежинки', 'Искры', 'Блик', 'Ели', 'Снег') or 'реол' in m.name or m.name.endswith('_глаз'): m.cycles.emission_sampling = 'NONE'
cy = sc.cycles; cy.device = 'CPU'; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 8; cy.transmission_bounces = 5; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.sample_clamp_indirect = 4; cy.caustics_reflective = cy.caustics_refractive = False
sc.cycles_curves.shape = 'RIBBONS'; sc.cycles_curves.subdivisions = 2
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .25
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT), compress=True)
print('готово', round(time.time() - t0, 1), 's; объектов', len(bpy.data.objects))
