import bpy
A = bpy.types.Action.bl_rna
print("PROBE", bpy.app.version_string)
for fn in ("fcurve_ensure_for_datablock",):
    if fn in A.functions:
        print("PROBE", fn, [(p.identifier, p.type, getattr(p, "default", None)) for p in A.functions[fn].parameters])
    else:
        print("PROBE", fn, "MISSING")
cb = bpy.types.ActionChannelbag.bl_rna if hasattr(bpy.types, "ActionChannelbag") else None
if cb:
    print("PROBE channelbag.fcurves.new", [(p.identifier, p.type) for p in bpy.types.ActionChannelbagFCurves.bl_rna.functions["new"].parameters])
    print("PROBE channelbag.fcurves.ensure" , [(p.identifier, p.type) for p in bpy.types.ActionChannelbagFCurves.bl_rna.functions["ensure"].parameters] if "ensure" in bpy.types.ActionChannelbagFCurves.bl_rna.functions else "MISSING")
e = bpy.context.preferences.edit
print("PROBE prefs: interpolation", e.keyframe_new_interpolation_type, "| handle", e.keyframe_new_handle_type, "| smoothing", e.fcurve_new_auto_smoothing, "| only needed", getattr(e, "use_keyframe_insert_needed", None), "| visual", getattr(e, "use_visual_keying", None))
ob = bpy.data.objects.new("probe", None); bpy.context.scene.collection.objects.link(ob)
act = bpy.data.actions.new("probeAction"); ob.animation_data_create().action = act
fc = act.fcurve_ensure_for_datablock(ob, "location", index=0)
fc.keyframe_points.add(3)
k = fc.keyframe_points[1]
print("PROBE add() gives: interpolation", k.interpolation, "| handles", k.handle_left_type, k.handle_right_type, "| type", k.type, "| easing", k.easing, "| select", k.select_control_point, k.select_left_handle, k.select_right_handle, "| fc.auto_smoothing", fc.auto_smoothing, "| extrap", fc.extrapolation, "| group", fc.group)
ob2 = bpy.data.objects.new("probe2", None); bpy.context.scene.collection.objects.link(ob2)
ob2.keyframe_insert("location", frame=1); ob2.keyframe_insert("location", frame=2)
a2 = ob2.animation_data.action; 
import itertools
fcs = [f for l in a2.layers for s in l.strips for b in s.channelbags for f in b.fcurves]
k2 = fcs[0].keyframe_points[0]
print("PROBE keyframe_insert gives: action", a2.name, "| slot", ob2.animation_data.action_slot.identifier if ob2.animation_data.action_slot else None, "| interpolation", k2.interpolation, "| handles", k2.handle_left_type, k2.handle_right_type, "| type", k2.type, "| select", k2.select_control_point, k2.select_left_handle, k2.select_right_handle, "| auto_smoothing", fcs[0].auto_smoothing, "| group", fcs[0].group.name if fcs[0].group else None, "| layers", len(a2.layers), [s.type for s in a2.layers[0].strips])
