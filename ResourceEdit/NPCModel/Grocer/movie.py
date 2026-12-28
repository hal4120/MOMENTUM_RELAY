import bpy as b,os
d=os.path.dirname(os.path.abspath(__file__))
b.ops.wm.open_mainfile(filepath=d+'/GrocerRigged.blend')
s=b.context.scene;s.render.resolution_x=368;s.render.resolution_y=480;s.camera.data.ortho_scale=2.02
s.render.fps=15;s.frame_end=60;s.render.frame_map_old=60;s.render.frame_map_new=30
s.cycles.samples=2
s.render.filepath=d+'/Idle.mp4'
if hasattr(s.render.image_settings,'media_type'):s.render.image_settings.media_type='VIDEO'
else:s.render.image_settings.file_format='FFMPEG'
s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264'
b.ops.render.render(animation=True)

