import bpy
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='/home/claude/game/assets/room_hall.glb')
for o in bpy.data.objects:
    if o.type!='MESH':continue
    n=[p for p in o.data.polygons if abs((o.matrix_world@p.center).x-.1)<.3 and abs((o.matrix_world@p.center).y-2.3)<.4 and (o.matrix_world@p.center).z<.6]
    if n:print('HIT',o.name,len(n),[tuple(round(a,3) for a in o.matrix_world@p.center) for p in n[:4]])
