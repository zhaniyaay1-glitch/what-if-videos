"""python render.py scene.blend out.png процент сэмплы [x0 x1 y0 y1 — область 0..1, y снизу]"""
import bpy, sys, time, os
f, out, pct, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f)); s = bpy.context.scene; r = s.render
r.resolution_percentage = pct; s.cycles.samples = spp; r.filepath = os.path.abspath(out)
r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '16'
if len(sys.argv) > 5:
    r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = map(float, sys.argv[5:9])
t = time.time(); bpy.ops.render.render(write_still=True); print('рендер', round(time.time() - t, 1), 's')
