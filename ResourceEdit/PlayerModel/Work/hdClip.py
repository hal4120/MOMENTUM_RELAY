import bpy as b,os,glob
s=b.context.scene
files=sorted(glob.glob('ResourceEdit/PlayerModel/Work/HDSource/final???.jpg'))
assert len(files)==511
files=files[:343]+[files[343+round(i*2.5)] for i in range(67)]
seq=s.sequence_editor_create().strips
v=seq.new_image('CanalBend',os.path.abspath(files[0]),1,1)
for f in files[1:]:v.elements.append(os.path.basename(f))
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=24;s.frame_end=len(files)
seq.new_sound('Flywheel',os.path.abspath('Project/Data/Sound/KomaWake.wav'),2,66)
s.render.image_settings.file_format='FFMPEG';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.audio_codec='AAC';s.render.ffmpeg.constant_rate_factor='HIGH';s.render.filepath=os.path.abspath('ResourceEdit/PlayerModel/HD/Opening.mp4')
b.ops.render.render(animation=True)


