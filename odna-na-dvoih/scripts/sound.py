"""Оригинальный звук пилота: музыкальная шкатулка, стук сердца, ветер. python sound.py out.wav"""
import sys, numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.io import wavfile
SR, T = 48000, 8.0; n = int(SR * T); rng = np.random.default_rng(11); mix = np.zeros((n + SR * 3, 2)); wet = np.zeros_like(mix)
hz = lambda s: 440 * 2 ** (({'C': -9, 'D': -7, 'E': -5, 'F': -4, 'G': -2, 'A': 0, 'B': 2}[s[0]] + 12 * (int(s[-1]) - 4)) / 12)


def put(x, t, g=1., pan=0., send=.35):
    i = int(t * SR); m = min(len(x), len(mix) - i); a = (pan + 1) * np.pi / 4; st = np.c_[x[:m] * np.cos(a), x[:m] * np.sin(a)] * g * 1.41
    mix[i:i + m] += st; wet[i:i + m] += st * send


def bell(f, d=1.6, br=1.):
    t = np.arange(int(d * SR)) / SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2) + .38 * br * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 5) + .22 * br * np.sin(2 * np.pi * f * 4.07 * t) * np.exp(-t * 9) + .10 * br * np.sin(2 * np.pi * f * 6.9 * t) * np.exp(-t * 16)
    return x * np.minimum(t / .003, 1)


def pad(fs, d, a=.6, r=.8):
    t = np.arange(int(d * SR)) / SR; x = 0
    for f in fs:
        for q in (-.18, .12, .3): x = x + np.sin(2 * np.pi * f * (1 + q * .004) * t + rng.uniform(0, 6)) + .25 * np.sin(4 * np.pi * f * t + rng.uniform(0, 6))
    return x / len(fs) / 3 * np.clip(t / a, 0, 1) * np.clip((d - t) / r, 0, 1)


def thump(g=1.):
    t = np.arange(int(.32 * SR)) / SR; f = 48 + 60 * np.exp(-t * 38)
    return g * (np.sin(2 * np.pi * np.cumsum(f) / SR) + .35 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 15) * np.minimum(t / .004, 1)


def noise(d, lo, hi):
    return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), rng.normal(0, 1, int(d * SR)))


def beat(t, g):
    put(thump(), t, g, 0, .08); put(thump(), t + .17, g * .7, 0, .08)


# ветер
w = noise(T + .5, 250, 900); tt = np.arange(len(w)) / SR
for p, ph in ((-.7, 0), (.7, 1.7)): put(w * (.6 + .4 * np.sin(2 * np.pi * .22 * tt + ph)) * np.clip(tt / .3, 0, 1), 0, .020, p, .1)
# подклад: ля минор — фа — до, перед концом замолкает
put(pad([hz('A2'), hz('E3'), hz('C4')], 2.9, .25, .7), 0, .15); put(pad([hz('F2'), hz('C3'), hz('A3'), hz('E4')], 3.2, .5, .5), 2.45, .16)
put(pad([hz('C3'), hz('G3'), hz('E4'), hz('G4')], 1.95, .06, .9), 5.42, .19)
# шкатулка
for t, s, g in [(.08, 'E5', .26), (.62, 'D5', .22), (1.18, 'C5', .18), (1.86, 'A4', .15), (2.62, 'A4', .2), (2.98, 'C5', .2), (3.32, 'F5', .22),
                (6.00, 'G5', .2), (6.28, 'E5', .19), (6.66, 'D5', .15), (7.12, 'C5', .11)]: put(bell(hz(s)), t, g, .15 * np.sin(t * 5))
run = ['F4', 'A4', 'C5', 'E5', 'F5', 'A5', 'C6', 'E6', 'G6']
for k, s in enumerate(run): put(bell(hz(s), 1.2), 3.66 + k * .195, .12 + .012 * k, -.6 + 1.2 * k / 8)
for s, g in (('C5', .22), ('E5', .20), ('G5', .20), ('C6', .22), ('E6', .10)): put(bell(hz(s), 2.2, .7), 5.42 + rng.uniform(0, .02), g, rng.uniform(-.4, .4), .55)
# искры и полёт слева направо
for k in range(46):
    t = rng.uniform(3.62, 5.4); put(bell(rng.uniform(2400, 5200), .35, .3), t, rng.uniform(.008, .026), -.7 + 1.4 * (t - 3.62) / 1.78, .5)
fl = noise(1.95, 900, 4200); q = np.arange(len(fl)) / len(fl); fl *= np.sin(np.pi * q ** 1.6) ** 2
put(fl * (1 - q), 3.55, .030, -.7); put(fl * q, 3.55, .036, .7)
# сердце гаснет
t = np.arange(int(.7 * SR)) / SR; f = 900 * np.exp(-t * 2.6); put(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / .7) ** 2, 1.12, .045)
for t, g in ((.02, .42), (.62, .36), (1.24, .22)): beat(t, g)
for t, g in ((2.78, .20), (3.22, .26)): beat(t, g)
put(thump(), 5.42, .55)
for t, g in ((5.86, .34), (6.52, .32), (7.18, .30), (7.72, .24)): beat(t, g)
ir = rng.normal(0, 1, (int(1.9 * SR), 2)) * np.exp(-np.arange(int(1.9 * SR)) / SR * 3.4)[:, None]; ir = sosfilt(butter(1, 4800, fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
out = mix + .55 * np.c_[[fftconvolve(wet[:, c], ir[:, c])[:len(mix)] for c in (0, 1)]].T
out = out[:n]; out *= np.clip((T - np.arange(n) / SR) / .12, 0, 1)[:, None]; out = np.tanh(out / np.abs(out).max() * 1.1) * .8
wavfile.write(sys.argv[1], SR, (out * 32767).astype(np.int16))
