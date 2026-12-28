import bpy as b, os
out=os.path.abspath('ResourceEdit/PlayerModel/OpeningBody/R15/Export')
os.makedirs(out+'/Texture',exist_ok=True)
ctx=b.context
r=b.data.objects['SmartRigArmature']
r.data.pose_position='REST'
ctx.scene.frame_set(1)
dep=ctx.evaluated_depsgraph_get()
parts=[]
for o in list(ctx.scene.objects):
    if o.type!='MESH' or o.hide_viewport: continue
    ev=o.evaluated_get(dep)
    mesh=b.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dep)
    if o.name=='Neck':
        # The open neck tube was wound inward. Check the radial direction
        # so a later outward-wound source does not get reversed again.
        if sum(p.center.x*p.normal.x for p in mesh.polygons)<0:
            mesh.flip_normals()
            mesh.update()
    p=b.data.objects.new('Part',mesh)
    ctx.scene.collection.objects.link(p)
    p.matrix_world=ev.matrix_world.copy()
    if o.parent_type=='BONE':
        # Replace facial control groups with rigid head binding.

        for g in o.vertex_groups: p.vertex_groups.new(name=g.name)
        p.vertex_groups.clear()
        p.vertex_groups.new(name=o.parent_bone).add(range(len(mesh.vertices)),1,'REPLACE')
    else:
        for g in o.vertex_groups:
            if g.name not in p.vertex_groups: p.vertex_groups.new(name=g.name)
    # Mark rigid pouch modules in UV0 before joining. These parts use solid colours.
    kit=o.animation_data and any(d.driver.variables and d.driver.variables[0].name=='lift' for d in o.animation_data.drivers)
    if kit or o.name.startswith('Cornea.'):
        uv=mesh.uv_layers.active or mesh.uv_layers.new(name='UVMap')
        if kit:
            side=1 if o.animation_data.drivers[0].driver.variables[0].targets[0].bone_target=='LeftUpLeg' else -1
            for loop in uv.data: loop.uv=(8+side,.5)
        else:
            for loop in mesh.loops:
                x,y,z=p.matrix_world@mesh.vertices[loop.vertex_index].co
                uv.data[loop.index].uv=(.5+(x-(.0485 if x>0 else -.0485))*13.03,.5+(z-1.6758)*11.60)
    if mesh.uv_layers.active: mesh.uv_layers.active.name='UVMap'
    parts.append(p)
b.ops.object.select_all(action='DESELECT')
for p in parts:p.select_set(True)
q=max(parts,key=lambda p:len(p.data.vertices))
ctx.view_layer.objects.active=q
b.ops.object.join()
q.name='HeroR15'
q.modifiers.new('Skin','ARMATURE').object=r
q.parent=r
q.matrix_parent_inverse=r.matrix_world.inverted()
r.select_set(True)
for m in q.data.materials:
    if not m or not m.node_tree:continue
    tree=m.node_tree
    for n in list(tree.nodes):
        if n.type!='TEX_IMAGE' or not n.image:continue
        im=n.image
        name=im.name.split('.')[0]
        if name in ('Base','Cloth','GloveHem') or name.startswith('Honey iris'):
            path=out+'/Texture/'+name.replace(' ','')+'.png'
            if name.startswith('Honey iris'):
                im.file_format='PNG'
                ctx.scene.render.image_settings.file_format='PNG'
                ctx.scene.view_settings.view_transform='Standard'
                im.save_render(path,scene=ctx.scene)
            elif not os.path.exists(path): im.save(filepath=path)
            im.filepath=path
            bs=next(x for x in tree.nodes if x.type=='BSDF_PRINCIPLED')
            tree.links.new(n.outputs[0],bs.inputs[0])
        else: tree.nodes.remove(n)
print(len(q.data.loop_triangles),len(q.data.materials),len(q.vertex_groups),sum(not v.groups for v in q.data.vertices))
b.ops.export_scene.fbx(filepath=out+'/PlayerR15Rig.fbx',use_selection=True,add_leaf_bones=False,bake_anim=False,path_mode='RELATIVE',object_types={'MESH','ARMATURE'},use_triangles=True,apply_scale_options='FBX_SCALE_ALL')




