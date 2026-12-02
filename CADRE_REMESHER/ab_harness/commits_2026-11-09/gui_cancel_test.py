"""Real window: press the button, open another file two seconds in, then check the button is live and a second
cleanup runs to the end.   Blender --factory-startup --python gui_cancel_test.py -- <src dir> <scratch> <report.json>"""
import bpy, sys, os, json, time, subprocess
a = sys.argv[sys.argv.index('--') + 1:]
src, scratch, report = a
sys.dont_write_bytecode = True
sys.path.insert(0, src)
import quadre
from quadre.operator import QUADRE_OT_cleanup
quadre.register()
state = {'phase': 0, 'log': [], 't0': time.time(), 'wait': 0}
other = os.path.join(scratch, 'other.blend')

def log(*x):
    state['log'].append(' '.join(str(i) for i in x)); print("GUI", *x, flush=True)

def done(ok):
    json.dump({'ok': ok, 'log': state['log']}, open(report, 'w'), indent=1)
    bpy.ops.wm.quit_blender()

def ctx():
    win = bpy.context.window_manager.windows[0]
    area = [ar for ar in win.screen.areas if ar.type == 'VIEW_3D'][0]
    region = [rg for rg in area.regions if rg.type == 'WINDOW'][0]
    return dict(window=win, area=area, region=region)

def monkey(levels):
    bpy.ops.mesh.primitive_monkey_add()
    ob = bpy.context.active_object
    m = ob.modifiers.new('s', 'SUBSURF'); m.levels = levels
    bpy.ops.object.modifier_apply(modifier=m.name)
    return ob

def runners():
    out = subprocess.run(['pgrep', '-f', 'engine_runner.py'], capture_output=True, text=True).stdout.split()
    return len(out)

def step():
    try:
        if time.time() - state['t0'] > 240:
            log("TIMEOUT in phase", state['phase']); done(False); return None
        p = state['phase']
        if p == 0:
            with bpy.context.temp_override(**ctx()):
                monkey(1)
                bpy.ops.wm.save_as_mainfile(filepath=other, copy=True)
                ob = monkey(3)
                bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
                bpy.context.scene.kb_quadre.quad_count = 4000
                r = bpy.ops.quadre.cleanup('INVOKE_DEFAULT')
            log("first press:", r, "| job running:", QUADRE_OT_cleanup.active_job is not None)
            state['phase'] = 1
            return 2.0
        if p == 1:
            job = QUADRE_OT_cleanup.active_job
            log("two seconds in: job running:", job is not None, "| stage:", getattr(job, 'stage', None), "| engine processes:", runners())
            state['job'] = job
            with bpy.context.temp_override(**ctx()):
                r = bpy.ops.wm.open_mainfile(filepath=other)
            log("opened another file:", r)
            state['phase'] = 2
            return 2.0
        if p == 2:
            job = state.get('job')
            log("after the file opened: job still marked as running:", QUADRE_OT_cleanup.active_job is not None,
                "| the old job was told to stop:", getattr(job, 'cancel_requested', None), "| engine processes still alive:", runners())
            obs = [o for o in bpy.data.objects if o.type == 'MESH']
            with bpy.context.temp_override(**ctx()):
                bpy.ops.object.select_all(action='DESELECT'); obs[0].select_set(True); bpy.context.view_layer.objects.active = obs[0]
                ok = bpy.ops.quadre.cleanup.poll()
                log("button usable in the new file:", ok)
                if not ok:
                    done(False); return None
                bpy.context.scene.kb_quadre.quad_count = 1000
                r = bpy.ops.quadre.cleanup('INVOKE_DEFAULT')
            log("second press:", r)
            state['phase'] = 3
            return 1.0
        if p == 3:
            if QUADRE_OT_cleanup.active_job is not None:
                state['wait'] += 1
                return 1.0
            clean = [o.name for o in bpy.data.objects if o.name.endswith('_clean')]
            log("second cleanup ended after about", state['wait'], "s; result objects:", clean, "| engine processes left:", runners())
            done(bool(clean)); return None
    except Exception as e:
        import traceback
        log("EXCEPTION", repr(e), traceback.format_exc()[-600:]); done(False)
    return None

bpy.app.timers.register(step, first_interval=1.0, persistent=True)
