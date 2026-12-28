"""Prints step by step what the AI voices can do on this computer: python check_voices.py"""
import os, time
from pathlib import Path

os.environ.setdefault("HF_HOME", str(Path(__file__).resolve().parent / "models" / "hub"))
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import server

V = server.Voice()
V.start()
while V.state == "loading":
    time.sleep(.3)
if V.state == "ready":
    for who, text in (("arman", "Тағы күту ме? Мен онсыз да көп күттім."), ("dana", "Түсінемін. Қазір менеджерге хабарласамын."), ("arman", "Сонда кімнің кінәсі? Маған бәрібір кім кешіккені!")):
        t = time.time()
        a = V.run(lambda: V.speak(who, text))
        t1 = time.time()
        import numpy as np
        x = np.interp(np.arange(0, len(a), 1.5), np.arange(len(a)), a)
        heard = V.run(lambda: V.recognise(x))
        print(f"{who}: {len(a) / 24000:.1f} s of speech made in {t1 - t:.1f} s, understood in {time.time() - t1:.1f} s: {heard}", flush=True)
print("result:", V.state, flush=True)
os._exit(0)
