import bpy as b,os,glob
s=b.context.scene
files=sorted(glob.glob('ResourceEdit/PlayerModel/Work/hand/*.png'))[-32:]
seq=s.sequence_editor_create().strips.new_image('Motion',os.path.abspath(files[0]),1,1)
for f in files[1:]:seq.elements.append(os.path.basename(f))
s.render.resolution_x=600;s.render.resolution_y=480;s.render.resolution_percentage=100;s.render.fps=20;s.frame_end=len(files)
s.render.image_settings.file_format='FFMPEG';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.filepath=os.path.abspath('ResourceEdit/PlayerModel/Animation/AirFlailHand.mp4')
b.ops.render.render(animation=True)

