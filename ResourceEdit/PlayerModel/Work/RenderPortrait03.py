import bpy as b,os
root=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R03')
b.ops.wm.open_mainfile(filepath=root+'/Portrait03.blend')
S=b.context.scene
S.render.resolution_percentage=80;S.cycles.samples=4
S.render.use_persistent_data=True
im=S.render.image_settings
if hasattr(im,'media_type'):im.media_type='VIDEO'
im.file_format='FFMPEG';S.render.ffmpeg.format='MPEG4';S.render.ffmpeg.codec='H264';S.render.ffmpeg.constant_rate_factor='HIGH'
S.render.filepath=root+'/Acting.mp4'
b.ops.render.render(animation=True)

