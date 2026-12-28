# Runs inside Blender in the background:  blender -b --python make_film.py
# 1. serves this folder to a browser window on this computer only, which draws the people over the room picture
# 2. joins the pieces with the sound into one 360 video file
import bpy, os, sys, json, threading, time, struct, secrets, subprocess, http.server, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
CFG = {}
if os.path.exists(os.path.join(HERE, "test.json")):  # a short trial run instead of the whole film
    with open(os.path.join(HERE, "test.json"), encoding="utf-8") as _f:
        CFG = json.load(_f)
OUT = os.path.join(HERE, CFG.get("out", "out"))
os.makedirs(OUT, exist_ok=True)
FINAL = os.environ.get("FILM") or os.path.join(os.path.dirname(HERE), CFG.get("film", "Check-in_360_KZ.mp4"))
TOKEN = secrets.token_hex(8)
done = threading.Event()
state = {"frames": 0}


def log(*a):
    with open(os.path.join(HERE, "film.log"), "a", encoding="utf-8") as f:
        f.write(time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a) + "\n")


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".mjs": "text/javascript", ".js": "text/javascript", ".gz": "application/octet-stream", ".webp": "image/webp"}

    def __init__(self, *a):
        super().__init__(*a, directory=HERE)

    def log_message(self, *a):
        pass

    def arg(self):
        u = urllib.parse.urlparse(self.path)
        return u.path.strip("/"), {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}

    def reply(self, code, body=b"ok"):
        self.send_response(code)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        p, q = self.arg()
        if p == "have":
            return self.reply(200, json.dumps([int(f[4:7]) for f in os.listdir(OUT) if f.startswith("seg_") and f.endswith(".mp4")]).encode())
        super().do_GET()

    def do_POST(self):
        p, q = self.arg()
        n = int(self.headers.get("Content-Length") or 0)
        if q.get("t") != TOKEN:
            return self.reply(403, b"no")
        if p in ("seg", "still"):
            name = os.path.join(OUT, "seg_%03d.mp4" % int(q["i"]) if p == "seg" else "still_%05d.jpg" % int(q["i"]))
            with open(name + ".part", "wb") as f:
                while n > 0:
                    b = self.rfile.read(min(n, 1 << 20))
                    if not b:
                        return self.reply(400, b"cut")
                    f.write(b)
                    n -= len(b)
            os.replace(name + ".part", name)
        else:
            t = self.rfile.read(min(n, 4000)).decode("utf-8", "replace")
            if p == "log":
                log(t)
            if p == "done":
                state["frames"] = int(q["frames"])
                self.reply(200)
                return done.set()
        self.reply(200)


def stay_awake(on):
    """asks Windows not to fall asleep while the film is being made; changes no settings"""
    if os.name == "nt":
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 if on else 0x80000000)


def fetch_room(url, hours=10, pause=60):
    """waits for the finished picture of the room: one PNG image, 3840 x 1920, from one fixed address"""
    log("waiting for the room picture")
    end = time.time() + hours * 3600
    while time.time() < end:
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                b = r.read(60_000_000)
            if b[:8] == b"\x89PNG\r\n\x1a\n" and b[-8:-4] == b"IEND" and struct.unpack(">II", b[16:24]) == (3840, 1920):
                name = os.path.join(HERE, "rend", "plate", "plate3840.png")
                with open(name + ".part", "wb") as f:
                    f.write(b)
                os.replace(name + ".part", name)
                log("room picture received", len(b))
                return True
            log("the address did not give a complete room picture")
        except Exception as e:
            if getattr(e, "code", None) != 404:
                log("not yet:", e)
        time.sleep(pause)
    return False


def render():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = "http://127.0.0.1:%d/rend/act.html?kit&movie&t=%s%s" % (srv.server_address[1], TOKEN, os.environ.get("FILM_ARGS") or CFG.get("args", ""))
    log("address ready")
    if os.environ.get("FILM_BROWSER"):
        cmd = os.environ["FILM_BROWSER"].split("|") + [url]
    else:
        edge = next(p for p in (os.path.join(os.environ.get(k, ""), r"Microsoft\Edge\Application\msedge.exe") for k in ("ProgramFiles(x86)", "ProgramFiles")) if os.path.exists(p))
        cmd = [edge, "--app=" + url, "--user-data-dir=" + os.path.join(HERE, "browser"), "--no-first-run", "--window-size=1100,640", "--force_high_performance_gpu", "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--disable-backgrounding-occluded-windows", "--disable-features=CalculateNativeWinOcclusion"]
    p = subprocess.Popen(cmd)
    log("browser started", p.pid)
    ok = done.wait(4 * 3600)
    time.sleep(3)
    srv.shutdown()
    return ok


def join(total):
    segs = sorted(f for f in os.listdir(OUT) if f.startswith("seg_") and f.endswith(".mp4"))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    S.render.fps = 30
    S.sequence_editor_create()
    st = S.sequence_editor.strips if hasattr(S.sequence_editor, "strips") else S.sequence_editor.sequences
    at = 1
    for s in segs:
        m = st.new_movie(s, os.path.join(OUT, s), 1, at)
        at += m.frame_final_duration
        w, h = m.elements[0].orig_width, m.elements[0].orig_height
    st.new_sound("sound", os.path.join(HERE, "mix.flac"), 2, 1)
    S.frame_start, S.frame_end = 1, at - 1
    log("pieces", len(segs), "frames", at - 1, "expected", total, "size", w, h)
    S.view_settings.view_transform, S.view_settings.look = "Standard", "None"
    S.sequencer_colorspace_settings.name = "sRGB"
    r = S.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.use_compositing, r.use_sequencer, r.dither_intensity = False, True, 0
    try:
        r.image_settings.media_type = "VIDEO"
    except AttributeError:
        pass
    r.image_settings.file_format = "FFMPEG"
    f = r.ffmpeg
    f.format, f.codec, f.constant_rate_factor, f.ffmpeg_preset, f.gopsize = "MPEG4", "H264", os.environ.get("FILM_CRF", "HIGH"), "GOOD", 60
    f.audio_codec, f.audio_bitrate, f.audio_mixrate, f.audio_channels = "AAC", 192, 48000, "STEREO"
    raw = os.path.join(OUT, "joined.mp4")
    r.filepath, r.use_file_extension = raw, False
    t = [time.time()]

    def tick(sc, *a):
        if sc.frame_current % 300 == 0:
            log("joining", sc.frame_current, "of", sc.frame_end, "%.0f s" % (time.time() - t[0]))
    bpy.app.handlers.render_post.append(tick)
    bpy.ops.render.render(animation=True)
    return raw


XML = ('<?xml version="1.0"?><rdf:SphericalVideo xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:GSpherical="http://ns.google.com/videos/1.0/spherical/">'
       '<GSpherical:Spherical>true</GSpherical:Spherical><GSpherical:Stitched>true</GSpherical:Stitched><GSpherical:StitchingSoftware>Blender</GSpherical:StitchingSoftware>'
       '<GSpherical:ProjectionType>equirectangular</GSpherical:ProjectionType></rdf:SphericalVideo>').encode()


def box(kind, data):
    return struct.pack(">I", len(data) + 8) + kind + data


def boxes(b, i=0, end=None):
    end = len(b) if end is None else end
    while i < end:
        n, k = struct.unpack(">I4s", b[i:i + 8])
        yield k, b[i + 8:i + n]
        i += n


def mark360(src, dst):
    """adds the 360 marks and puts the index first, so that web players start at once"""
    top = []
    with open(src, "rb") as f:
        size = os.path.getsize(src)
        i = 0
        while i < size:
            f.seek(i)
            n, k = struct.unpack(">I4s", f.read(8))
            head = 8
            if n == 1:
                n, head = struct.unpack(">Q", f.read(8))[0], 16
            if n == 0:
                n = size - i
            top.append((k, i, n, head))
            i += n
        f.seek(next(t for t in top if t[0] == b"moov")[1])
        moov = f.read(next(t for t in top if t[0] == b"moov")[2])
    ftyp = next(t for t in top if t[0] == b"ftyp")
    mdat = [t for t in top if t[0] == b"mdat"]
    assert len(mdat) == 1

    def build(shift):
        def walk(k, d, video):
            if k in (b"moov", b"mdia", b"minf", b"stbl"):
                return box(k, b"".join(walk(a, c, video) for a, c in boxes(d)))
            if k == b"trak":
                v = b"vide" in d[:400] or b"vmhd" in d
                return box(k, b"".join(walk(a, c, v) for a, c in boxes(d)) + (box(b"uuid", bytes.fromhex("ffcc8263f8554a938814587a02521fdd") + XML) if v else b""))
            if k == b"stco":
                n = struct.unpack(">I", d[4:8])[0]
                return box(k, d[:8] + struct.pack(">%dI" % n, *(x + shift for x in struct.unpack(">%dI" % n, d[8:8 + 4 * n]))))
            if k == b"co64":
                n = struct.unpack(">I", d[4:8])[0]
                return box(k, d[:8] + struct.pack(">%dQ" % n, *(x + shift for x in struct.unpack(">%dQ" % n, d[8:8 + 8 * n]))))
            if k == b"stsd" and video:
                (e, body), = list(boxes(d, 8))
                z = b"\0\0\0\0"
                body += box(b"st3d", z + b"\0") + box(b"sv3d", box(b"svhd", z + b"Blender\0") + box(b"proj", box(b"prhd", z + b"\0" * 12) + box(b"equi", z + b"\0" * 16)))
                return box(k, d[:8] + box(e, body))
            return box(k, d)
        return walk(b"moov", moov[8:], False)
    n0 = len(build(0))
    shift = ftyp[2] + n0 - mdat[0][1]
    new = build(shift)
    assert len(new) == n0
    with open(src, "rb") as f, open(dst + ".part", "wb") as o:
        f.seek(ftyp[1])
        o.write(f.read(ftyp[2]))
        o.write(new)
        f.seek(mdat[0][1])
        left = mdat[0][2]
        while left:
            b = f.read(min(left, 1 << 22))
            o.write(b)
            left -= len(b)
    os.replace(dst + ".part", dst)


if __name__ == "__main__":
    try:
        log("start, Blender", bpy.app.version_string)
        stay_awake(True)
        if CFG.get("room_url") and not fetch_room(CFG["room_url"]):
            log("ERROR the room picture did not arrive")
        elif render():
            raw = join(state["frames"])
            mark360(raw, FINAL)
            log("FINISHED", os.path.basename(FINAL), "%.1f MB" % (os.path.getsize(FINAL) / 1e6))
        else:
            log("ERROR the browser did not finish")
    except Exception as e:
        import traceback
        log("ERROR", traceback.format_exc())
    finally:
        stay_awake(False)
