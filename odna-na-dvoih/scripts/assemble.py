"""Сборка: python assemble.py папка_кадров звук.wav шрифт.woff out.mp4 [шаг кадров]"""
import sys, os, subprocess, numpy as np, imageio.v3 as iio
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter
SRC, WAV, FONT, OUT = sys.argv[1:5]; STEP = int(sys.argv[5]) if len(sys.argv) > 5 else 1
W, H, FPS, N = 1080, 1920, 24, 192
CAP = [(.20, 2.38, ['Сердце зайчонка гасло']), (2.70, 5.25, ['У Пуха осталась', 'последняя жизнь']), (5.85, 8.1, ['И он её отдал'])]


def grade(a):
    """свечение и виньетка, как у стоп-кадра"""
    h, w, _ = a.shape; k = w / 1080
    hi = a * np.clip((a.max(-1, keepdims=True) - .80) / .2, 0, 1) ** 1.5
    b = sum(g * np.stack([gaussian_filter(hi[..., c], r * k) for c in range(3)], -1) for r, g in ((5, .16), (18, .14), (55, .12)))
    o = 1 - (1 - a) * (1 - np.clip(b, 0, 1)); m = o.mean(-1, keepdims=True); o = np.clip(m + (o - m) * 1.10, 0, 1); o = o + .16 * (o * o * (3 - 2 * o) - o)
    y, x = np.mgrid[0:h, 0:w]; r = np.hypot((x / w - .5) * 1.05, (y / h - .54) * .95)
    return np.clip(o * (1 - .42 * np.clip(r - .32, 0, 1) ** 1.3)[..., None], 0, 1)


def caption(lines):
    f = ImageFont.truetype(FONT, 80); im = Image.new('RGBA', (W, 330), (0, 0, 0, 0)); sh = im.copy(); d = ImageDraw.Draw(im); s = ImageDraw.Draw(sh); y = 165 - 50 * len(lines)
    for l in lines:
        s.text((W / 2, y + 54), l, font=f, anchor='mm', fill=(16, 14, 48, 230), stroke_width=12, stroke_fill=(16, 14, 48, 230))
        d.text((W / 2, y + 50), l, font=f, anchor='mm', fill=(255, 250, 240, 255), stroke_width=6, stroke_fill=(38, 32, 86, 255)); y += 100
    return Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), im)


def frame(i):
    a = iio.imread(os.path.join(SRC, f'f{i - i % STEP:04d}.png'))[..., :3]; a = a.astype(np.float32) / np.iinfo(a.dtype).max
    im = Image.fromarray((grade(a) * 255 + .5).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    if a.shape[1] < W: im = im.filter(ImageFilter.UnsharpMask(1.6, 55, 2))
    t = i / FPS; im = im.convert('RGBA')
    for a0, a1, l in CAP:
        if a0 <= t < a1:
            u = min((t - a0) / .22, 1); v = min((a1 - t) / .15, 1); k = 1 + .10 * (1 - u) ** 2 * -1 + .04 * np.sin(np.pi * u); c = caption(l); c = c.resize((int(W * k), int(330 * k)), Image.BICUBIC)
            c.putalpha(c.getchannel('A').point(lambda p: int(p * min(u * 1.4, 1) * v))); im.alpha_composite(c, (max((W - c.width) // 2, 0), 1530 - c.height // 2), (max((c.width - W) // 2, 0), 0))
    return im.convert('RGB').tobytes()


if __name__ == '__main__':
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', WAV, '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', '-ar', '48000',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', '8', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(3) as ex:
        for b in ex.map(frame, range(N), chunksize=4): p.stdin.write(b)
    p.stdin.close(); sys.exit(p.wait())
