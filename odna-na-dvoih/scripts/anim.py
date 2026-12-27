"""Пилот «Одна на двоих», 8 с, 24 к/с.
python anim.py scene.blend папка процент сэмплы [шаг [первый [последний]]] — готовые кадры пропускаются."""
import bpy, sys, os, math, time
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from heart import set_heart

FPS, N = 24, 192
CUTS = (2.5, 5.5)           # склейки, с
D = bpy.data


def key(t, ks):
    """ключи (время, значение) с плавным входом и выходом"""
    if t <= ks[0][0]: return ks[0][1]
    for (a, x), (b, y) in zip(ks[:-1], ks[1:]):
        if t <= b:
            u = (t - a) / max(b - a, 1e-6); u = u * u * (3 - 2 * u); return x + (y - x) * u
    return ks[-1][1]


def vkey(t, ks):
    return Vector([key(t, [(a, v[i]) for a, v in ks]) for i in range(3)])


def bump(t, c, w):
    return max(0., 1 - abs(t - c) / w)


# ---------- яркость сердец ----------
def hearts(t):
    beat = 1 + .16 * max(0, math.sin(2 * math.pi * 1.25 * t)) ** 4
    b = key(t, [(0, 1), (.22, .95), (.34, .30), (.46, .85), (.70, .75), (.84, .12), (.98, .55), (1.18, .30), (1.55, 0), (5.36, 0), (5.46, 1.55), (5.95, 1)])
    k = key(t, [(0, 1), (3.35, 1), (3.62, 1.7), (3.95, .12), (4.15, 0)])
    return dict(bunny=b * (beat if t > 5.6 else 1), kitten=k * (beat if t < 3.3 else 1))


# ---------- головы: наклон вперёд, крен, поворот (добавка к исходной позе, градусы) ----------
HEAD = dict(
    bunny=dict(
        x=[(0, 4), (.35, 4), (.80, 15), (1.45, 17), (1.95, 12), (2.45, 9), (3.4, 5), (5.15, 9), (5.42, 11), (5.62, -9), (5.95, -3), (6.75, -2), (7.15, 3), (8, 6)],
        y=[(0, 0), (1.0, 0), (1.9, 5), (2.5, 3), (5.4, 2), (5.65, -3), (6.7, -2), (7.2, 2), (8, 5)],
        z=[(0, 8), (.8, 10), (1.5, 10), (2.15, -8), (3.4, -2), (5.3, 5), (5.65, 6), (6.6, 6), (7.05, -6), (8, -8)]),
    kitten=dict(
        x=[(0, 2), (2.55, 1), (2.85, 14), (3.25, 15), (3.6, 4), (4.3, 2), (5.4, 3), (6.05, 2), (6.7, 11), (7.3, 17), (8, 21)],
        y=[(0, 0), (2.5, 0), (3.3, -3), (3.7, 4), (5.5, 3), (6.2, 2), (7.3, -5), (8, -7)],
        z=[(0, 0), (2.6, 2), (2.95, -8), (3.3, -8), (3.7, 2), (5.4, 6), (6.3, 3), (7.4, -4), (8, -5)]))
# верхнее веко: 0 — открыто, 1 — закрыто
LID = dict(
    bunny=[(0, 0), (.35, 0), (.8, .10), (1.6, .20), (2.05, .06), (2.5, .06), (5.35, .04), (5.50, 0), (6.9, 0), (7.3, .05), (8, .10)],
    kitten=[(0, 0), (2.6, 0), (2.9, .22), (3.3, .22), (3.6, .05), (5.4, .05), (5.95, .10), (6.40, .45), (6.62, .26), (7.10, .78), (7.42, 1), (8, 1)])
# грустный разрез глаз: внутренние углы век вверх
SAD = dict(bunny=[(0, .5), (.8, 1), (5.4, 1), (5.55, .1), (6.7, .2), (7.1, 1), (8, 1.3)], kitten=[(0, 0), (5.5, .2), (6.2, 1.1), (8, .9)])
BLINK = dict(bunny=[1.72, 3.15, 6.30], kitten=[.9, 3.42, 4.85])
MOUTH = dict(bunny=[(0, 0), (5.45, 0), (5.70, 1), (6.75, 1), (7.15, 0), (8, 0)], kitten=[(0, 0), (5.7, 0), (6.35, .8), (7.1, 1), (8, 1)])
# уши зайчонка: (наружу/назад) 0 — поза стоп-кадра, 1 — опущены, <0 — торчком
EARS = [(0, .05), (.75, .10), (1.75, 1), (2.6, .85), (3.6, .55), (5.36, .65), (5.52, -.55), (6.1, -.20), (6.8, -.1), (7.35, .55), (8, .75)]
EARK = [(0, 0), (2.6, 0), (2.9, .3), (3.6, 0), (6.0, .1), (7.3, .9), (8, 1)]


def headrot(ch, t):
    h = HEAD[ch]; w = .8 if ch == 'bunny' else 1.
    return [key(t, h['x']) + .5 * math.sin(t * 2.3 * w), key(t, h['y']) + .6 * math.sin(t * 1.7 * w + 1), key(t, h['z']) + .5 * math.sin(t * 1.3 * w + 2)]


def spring(target, f=3.0, z=.32, sub=8):
    """пружина: уши и хвост отстают от головы и качаются"""
    x, v, out, w = target(0), 0., [], 2 * math.pi * f
    for i in range(N + 1):
        out.append(x)
        for j in range(sub):
            dt = 1 / FPS / sub; tt = (i + j / sub) / FPS
            v += (w * w * (target(tt) - x) - 2 * z * w * v) * dt; x += v * dt
    return out


EB = spring(lambda t: key(t, EARS) + .018 * headrot('bunny', t)[0])
EK = spring(lambda t: key(t, EARK) + .015 * headrot('kitten', t)[0], 4, .4)
LAG = {ch: spring(lambda t, ch=ch: headrot(ch, t)[0], 2.4, .30) for ch in ('bunny', 'kitten')}


def smooth(t, a, b):
    u = min(max((t - a) / (b - a), 0), 1); return u * u * (3 - 2 * u)


class Rig:
    def __init__(s):
        s.sc = bpy.context.scene; s.cam = D.objects['Камера']
        s.rest = {o.name: (o.location.copy(), o.rotation_euler.copy(), o.scale.copy()) for o in D.objects}
        s.sparks = sorted((o for o in D.objects if o.name.startswith('искра')), key=lambda o: o.name)
        while len(s.sparks) < 60:
            o = s.sparks[0].copy(); s.sc.collection.objects.link(o); s.sparks.append(o)
        r = np.random.default_rng(5); s.sr = r.normal(0, 1, (60, 3)); s.ss = r.uniform(.007, .017, 60)
        s.flakes = [o for o in D.objects if o.name.startswith('снежинка')]
        n = len(s.flakes); s.f0 = np.c_[r.uniform(-4.5, 4.5, n), r.uniform(-2.6, 8, n), r.uniform(0, 6.5, n)]; s.fv = r.uniform(.22, .5, n); s.fp = r.uniform(0, 6.3, n)

    def rot(s, n, x=0, y=0, z=0):
        o = D.objects[n]; b = s.rest[n][1]; o.rotation_euler = (b.x + math.radians(x), b.y + math.radians(y), b.z + math.radians(z))

    def world(s, n, p=(0, 0, 0)):
        return D.objects[n].matrix_world @ Vector(p)

    def path(s, u):
        """путь сердца от медальона к медальону"""
        a, b = s.world('kitten_сердце'), s.world('bunny_сердце'); f = Vector((0, -1, 0))
        p0 = a + f * .10; p1 = a + f * .42 + Vector((0, 0, .30)); p2 = (a + b) / 2 + f * .62 + Vector((0, 0, .62)); p3 = b + f * .42 + Vector((0, 0, .34)); p4 = b + f * .08
        q = [p0, p1, p2, p3, p4]
        while len(q) > 1: q = [x.lerp(y, u) for x, y in zip(q[:-1], q[1:])]
        return q[0]

    @staticmethod
    def fly(t):
        return key(t, [(3.58, 0), (4.05, .20), (4.35, .30), (5.36, 1)])

    def pose(s, i):
        t = i / FPS; O = D.objects; shot = sum(t >= c - 1e-6 for c in CUTS)
        hk = hearts(t)
        for ch in ('bunny', 'kitten'):
            br = math.sin(2 * math.pi * t / (2.2 if ch == 'bunny' else 2.6)); a = .010
            if ch == 'kitten': a *= 1 - .7 * smooth(t, 6.3, 7.4)
            sq = 0
            if ch == 'bunny': sq = -.045 * bump(t, 5.44, .10) + .050 * bump(t, 5.62, .16)     # присел — подпрыгнул
            if ch == 'kitten': sq = -.030 * smooth(t, 6.4, 7.6) + .02 * bump(t, 3.62, .25)
            z = 1 + a * br + sq; O[ch].scale = (z ** -.5, z ** -.5, z)
            L = s.rest[ch][0]; O[ch].location = L + Vector((0, 0, (.10 * bump(t, 5.68, .17) ** .7 if ch == 'bunny' and t > 5.5 else 0)))
            x, y, zz = headrot(ch, t); s.rot(ch + '_голова', x, y, zz)
            hl = s.rest[ch + '_голова'][0]; O[ch + '_голова'].location = hl + Vector((0, -.0022 * max(x, 0), -.0022 * max(x, 0)))
        lag = LAG['bunny'][i] - headrot('bunny', t)[0]
        e = EB[i]
        s.rot('bunny_ухо_L', -34 * e + lag, -14 * e if e > 0 else -4 * e, 0); s.rot('bunny_ухо_R', -20 * e + lag, 34 * e, 0)
        for q, sg in (('L', -1), ('R', 1)): s.rot('kitten_ухо_' + q, -16 * EK[i], sg * 22 * EK[i], 0)
        s.rot('kitten_хвост_ось', 3 * math.sin(t * 2.1), 5 * math.sin(t * 2.6) * (1 - smooth(t, 6.2, 7.2)) + 16 * smooth(t, 6.4, 7.6), 6 * math.sin(t * 1.9) * (1 - smooth(t, 6.2, 7.2)))
        bpy.context.view_layer.update()
        # взгляд
        mk, mb = s.world('kitten_сердце'), s.world('bunny_сердце'); hb, hkit = s.world('bunny_голова', (0, -.6, -.02)), s.world('kitten_голова', (0, -.6, -.02))
        fly = s.path(s.fly(t))
        gaze = dict(
            bunny=vkey(t, [(0, mb), (1.5, mb), (1.85, hkit), (3.55, hkit), (3.85, fly), (5.4, fly), (5.6, Vector((.3, -6, 2.0))), (6.15, mb + Vector((0, -.2, .2))), (6.55, mb), (6.85, hkit), (8, hkit)]),
            kitten=vkey(t, [(0, hb), (2.62, hb), (2.85, mk), (3.45, mk), (3.75, fly), (5.4, fly), (5.75, hb), (8, hb + Vector((0, 0, -.5)))]))
        for ch in gaze:
            inv = O[ch + '_голова'].matrix_world.inverted(); lid = key(t, LID[ch])
            blink = max([bump(t, c, .10) for c in BLINK[ch]])
            for q in 'LR':
                e = O[f'{ch}_глаз_{q}']; d = (inv @ gaze[ch] - e.location).normalized()
                yaw = max(min(math.atan2(d.x, -d.y), math.radians(16)), -math.radians(16)); pit = max(min(math.asin(d.z), math.radians(14)), -math.radians(22))
                e.rotation_euler = (-pit, 0, yaw)
                open_ = max(-math.degrees(pit), -8) * .55
                full = 78 if ch == 'kitten' else 80
                up = open_ * (1 - lid) + full * lid; up += (full - up) * blink
                sg = (1 if q == 'R' else -1) * 11 * key(t, SAD[ch]); s.rot(f'{ch}_веко_верх_{q}', up, sg); cl = max(blink, lid ** 2); s.rot(f'{ch}_веко_низ_{q}', -28 * cl - (4 if ch == 'kitten' else 0), sg * cl)
                edge = (64 if ch == 'kitten' else 66) - up; g = min(max((edge - 26) / 12, .001), 1); O[f'{ch}_блики_{q}'].scale = (g,) * 3
            O[ch + '_рот'].data.shape_keys.key_blocks['Другой'].value = key(t, MOUTH[ch])
        # сердца
        for ch in hk: set_heart(ch, hk[ch])
        v = .001 + smooth(t, 3.58, 3.86) - smooth(t, 5.28, 5.40); on = v > .01
        for n in ('Летящее сердце', 'fly_свет', 'fly_ореол'): O[n].hide_render = not on
        O['Летящее сердце'].location = fly; O['Летящее сердце'].scale = (.135 * v * (1 + .10 * math.sin(t * 13)),) * 3; O['Летящее сердце'].rotation_euler = (0, 0, .5 * math.sin(t * 4.2))
        O['fly_свет'].location = fly + Vector((0, -.12, .02)); D.lights['fly_свет'].energy = 8 * v; O['fly_ореол'].scale = (.60 * max(v, .001),) * 3
        # искры: шлейф за сердцем и вспышка в конце
        for k, o in enumerate(s.sparks):
            if k < 40: t0 = 3.62 + 1.72 * k / 40; life = .55 + .35 * (k % 5) / 5; p0 = s.path(s.fly(t0)); vel = Vector(s.sr[k]) * .16 + Vector((0, 0, .05)); grav = -.18
            else: t0 = 5.38 + .004 * (k - 40); life = .75; p0 = mb + Vector((s.sr[k][0], -.3, s.sr[k][2])).normalized() * .24; vel = Vector((s.sr[k][0] * .75, -.25 - abs(s.sr[k][1]) * .3, s.sr[k][2] * .75 + .25)); grav = -.5
            u = (t - t0) / life
            if 0 <= u < 1:
                dt = t - t0; o.location = p0 + vel * dt * (1 - .35 * u) + Vector((0, 0, grav * dt * dt)); c = s.ss[k] * 1.25 * min(u * 8, 1) * (1 - u) ** .7
            else: c = .0001; o.location = (0, 30, -5)
            o.scale = (max(c / s.ss[0], .0001),) * 3
        for k, o in enumerate(s.flakes):
            z = (s.f0[k, 2] - s.fv[k] * t) % 6.5; o.location = (s.f0[k, 0] + .16 * math.sin(t * .9 + s.fp[k]) - .05 * t, s.f0[k, 1], z)
        # камера
        c = s.cam; u = [t / 2.5, (t - 2.5) / 3, (t - 5.5) / 2.5][shot]; e = u * u * (3 - 2 * u)
        if shot == 0: width, lens, tgt, off, fs = 2.50 - .20 * e, 105, Vector((.76, 0, 1.25 + .01 * e)), Vector((-.75, 0, .22)), 1.0
        elif shot == 1: width, lens, tgt, off, fs = 3.62 - .22 * e, 79, Vector((-.10 + .12 * e, 0, 1.36)), Vector((-.25 + .5 * e, 0, .22)), .55
        else: width, lens, tgt, off, fs = 2.84 - .14 * e, 92, Vector((.10 - .13 * e, 0, 1.40 - .01 * e)), Vector((1.35 - .25 * e, 0, .20)), .75
        dist = width * lens / 36; c.data.lens = lens; loc = tgt + Vector((0, -dist, 0)) + off + Vector((.012 * math.sin(t * 1.1), 0, .010 * math.sin(t * 1.6 + 1)))
        c.location = loc; c.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); c.data.dof.focus_distance = dist - .62; c.data.dof.aperture_fstop = fs
        for o in s.flakes:
            if (o.location - loc).length < 3.2: o.location.z = -4
        bpy.context.view_layer.update()
        for ch in hk:
            M = ch + '_сердце'; O[ch + '_свет'].location = s.world(M, (0, -3.4, .8)); O[ch + '_ореол'].location = s.world(M, (0, -1.6, 0))
        O['fly_ореол'].location = fly + (loc - fly).normalized() * .16
        for n in ('kitten_ореол', 'bunny_ореол', 'fly_ореол', 'Ореол луны'): O[n].rotation_euler = (loc - O[n].location).to_track_quat('Z', 'Y').to_euler()


if __name__ == '__main__':
    f, out, pct, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    step, a, b = [int(x) for x in sys.argv[5:8]] + [1, 0, N - 1][len(sys.argv[5:8]):]
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f)); os.makedirs(out, exist_ok=True); R = Rig(); sc = R.sc; r = sc.render
    r.resolution_percentage = pct; sc.cycles.samples = spp; r.use_persistent_data = True; sc.cycles.adaptive_threshold = .03; sc.cycles.use_animated_seed = False
    r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '16'
    for i in range(a, b + 1, step):
        p = os.path.join(os.path.abspath(out), f'f{i:04d}.png')
        if os.path.exists(p): continue
        t = time.time(); R.pose(i); r.filepath = p[:-4] + '_part.png'; bpy.ops.render.render(write_still=True); os.replace(r.filepath, p)
        print('кадр', i, round(time.time() - t, 1), 's', flush=True)
    print('всё', flush=True)
