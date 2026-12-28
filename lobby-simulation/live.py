# Live view of the hotel lobby scene, with a free camera.
# Watches lobby.blend in this folder and reloads it when the file changes.
# It only opens that one local file, with embedded scripts switched off.
import bpy, os, time
from mathutils import Euler, Vector
from math import radians

HERE = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(HERE, "lobby.blend")
HELP = "SPACE: play / stop   |   F: free camera   |   mouse: look   |   W A S D: move   |   Q / E: down / up   |   Shift: faster   |   left click: stop   |   panel: press N, then Lobby"
seen = {"t": 0, "size": -1}
view = {}


def views():
    for win in bpy.context.window_manager.windows:
        for a in win.screen.areas:
            if a.type == "VIEW_3D":
                yield win, a, next(r for r in a.regions if r.type == "WINDOW")


def keep_view():
    for _, a, _ in views():
        r = a.spaces.active.region_3d
        if r.view_perspective != "CAMERA":
            view.update(loc=r.view_location.copy(), rot=r.view_rotation.copy(), dist=r.view_distance)
        break


def look(a, pos, pitch=82, yaw=0):
    r = a.spaces.active.region_3d
    rot = Euler((radians(pitch), 0, radians(yaw))).to_quaternion()
    r.view_perspective = "PERSP"
    r.view_rotation = rot
    r.view_distance = 1.0
    r.view_location = Vector(pos) + rot @ Vector((0, 0, -1.0))


def set_view(shot=True):
    for win, a, _ in views():
        s = a.spaces.active
        s.lens = 24
        s.clip_start = 0.05
        s.clip_end = 60
        s.shading.type = "MATERIAL"
        s.overlay.show_overlays = False
        s.show_region_ui = True
        if view:
            r = s.region_3d
            r.view_perspective = "PERSP"
            r.view_location, r.view_rotation, r.view_distance = view["loc"], view["rot"], view["dist"]
        else:
            look(a, (0, 0, 1.6))
        win.workspace.status_text_set(HELP)
    if shot:
        bpy.app.timers.register(snap, first_interval=20)


def snap():
    # picture of this Blender window only, to check that the room shows correctly
    for win, a, reg in views():
        try:
            with bpy.context.temp_override(window=win, area=a, region=reg):
                bpy.ops.screen.screenshot(filepath=os.path.join(HERE, "window.png"), check_existing=False)
        except Exception as e:
            open(os.path.join(HERE, "window.txt"), "w").write(str(e))
        break


def tick():
    try:
        st = os.stat(FILE)
        if (st.st_mtime, st.st_size) != (seen["t"], seen["size"]) and time.time() - st.st_mtime > 1:
            first = seen["t"] == 0
            seen.update(t=st.st_mtime, size=st.st_size)
            if not first:
                keep_view()
            bpy.ops.wm.open_mainfile(filepath=FILE, load_ui=False, use_scripts=False)
            bpy.app.timers.register(lambda: set_view(), first_interval=0.5)
            bpy.app.timers.register(lambda: play(True, True), first_interval=3)
    except OSError:
        pass
    return 2.0


class LOBBY_OT_free(bpy.types.Operator):
    bl_idname = "lobby.free"
    bl_label = "Free camera (F)"
    bl_description = "Walk around: mouse looks, W A S D moves, Q and E go down and up, left click stops"

    def execute(self, context):
        for win, a, reg in views():
            if win == context.window:
                a.spaces.active.region_3d.view_perspective = "PERSP"
                with context.temp_override(window=win, area=a, region=reg):
                    bpy.ops.view3d.walk("INVOKE_DEFAULT")
                break
        return {"FINISHED"}


class LOBBY_OT_go(bpy.types.Operator):
    bl_idname = "lobby.go"
    bl_label = "Go to"
    spot: bpy.props.StringProperty()

    def execute(self, context):
        P = {"desk": ((0, 0, 1.6), 82, 0), "door": ((0, 7.9, 1.65), 84, 180), "lounge": ((-1.6, -0.6, 1.65), 78, 110), "top": ((0, -4.4, 3.0), 62, 0)}
        for _, a, _ in views():
            look(a, *P[self.spot])
        return {"FINISHED"}


class LOBBY_OT_light(bpy.types.Operator):
    bl_idname = "lobby.light"
    bl_label = "Real light on / off (slower)"

    def execute(self, context):
        for _, a, _ in views():
            sh = a.spaces.active.shading
            if sh.type == "RENDERED":
                sh.type = "MATERIAL"
            else:
                for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
                    try:
                        context.scene.render.engine = e
                        break
                    except TypeError:
                        pass
                sh.type = "RENDERED"
        return {"FINISHED"}


def play(on=True, restart=False):
    sc = bpy.context.scene
    for win, a, reg in views():
        with bpy.context.temp_override(window=win, area=a, region=reg, screen=win.screen):
            if win.screen.is_animation_playing and (not on or restart):
                bpy.ops.screen.animation_cancel(restore_frame=False)
            if restart:
                sc.frame_set(sc.frame_start)
            if on and not win.screen.is_animation_playing:
                bpy.ops.screen.animation_play(sync=True)
        break


class LOBBY_OT_play(bpy.types.Operator):
    bl_idname = "lobby.play"
    bl_label = "Play / stop (Space)"

    def execute(self, context):
        play(not context.screen.is_animation_playing)
        return {"FINISHED"}


class LOBBY_OT_jump(bpy.types.Operator):
    bl_idname = "lobby.jump"
    bl_label = "Jump to this moment"
    frame: bpy.props.IntProperty()

    def execute(self, context):
        context.scene.frame_set(self.frame)
        play(True)
        return {"FINISHED"}


class LOBBY_PT_panel(bpy.types.Panel):
    bl_label = "Lobby"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Lobby"

    def draw(self, context):
        c = self.layout.column(align=True)
        c.scale_y = 1.5
        marks = sorted(context.scene.timeline_markers, key=lambda m: m.frame)
        if marks:
            c.operator("lobby.play", icon="PLAY")
            s = context.scene.frame_current // 30
            c.label(text="Time %d:%02d" % (s // 60, s % 60))
            c.operator("lobby.jump", text="From the start").frame = context.scene.frame_start
            for m in marks:
                c.operator("lobby.jump", text=m.name).frame = max(0, m.frame - 30)
            c.separator()
        c.operator("lobby.free", icon="VIEW_PAN")
        for k, t in (("desk", "Your place at the desk"), ("door", "From the entrance"), ("lounge", "Lounge"), ("top", "Whole room")):
            c.operator("lobby.go", text=t).spot = k
        c.separator()
        c.operator("lobby.light")


for k in (LOBBY_OT_play, LOBBY_OT_jump, LOBBY_OT_free, LOBBY_OT_go, LOBBY_OT_light, LOBBY_PT_panel):
    bpy.utils.register_class(k)
kc = bpy.context.window_manager.keyconfigs.addon  # this session only, nothing is saved to preferences
if kc:
    kc.keymaps.new(name="3D View", space_type="VIEW_3D").keymap_items.new("lobby.free", "F", "PRESS")
bpy.app.timers.register(tick, first_interval=1.0, persistent=True)
