import bpy as b,os
root=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R02')
b.ops.wm.open_mainfile(filepath=root+'/Portrait.blend')
S=b.context.scene
for f in [1,36,38,42,58,100]:
 S.frame_set(f)
 print(f,[round(b.data.objects[n].data.shape_keys.key_blocks[1].value,3) for n in ('Lids.L','Lids.R','Lip rim')],b.data.objects['Gaze.L'].location[:],flush=True)
print(S.render.image_settings.bl_rna.properties['file_format'].enum_items.keys())
print([a for a in dir(S.render) if 'media' in a or 'ffmpeg' in a])
S.render.resolution_percentage=65;S.cycles.samples=3
S.render.use_persistent_data=True
im=S.render.image_settings
if hasattr(im,'media_type'):im.media_type='VIDEO'
im.file_format='FFMPEG';S.render.ffmpeg.format='MPEG4';S.render.ffmpeg.codec='H264';S.render.ffmpeg.constant_rate_factor='HIGH'
S.render.filepath=root+'/Acting.mp4'
S.frame_step=2;S.render.fps=15
b.ops.render.render(animation=True)

