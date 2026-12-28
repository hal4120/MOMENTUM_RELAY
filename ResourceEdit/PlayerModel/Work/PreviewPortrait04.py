import bpy as b,os
p=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R04/Acting.mp4')
c=b.data.movieclips.load(p);print(c.frame_duration,c.fps,c.size[:])
S=b.context.scene;seq=S.sequence_editor_create();seq.strips.new_movie('R04',p,1,1)
S.render.resolution_x=S.render.resolution_y=640;S.render.resolution_percentage=100;S.render.fps=30;S.view_settings.view_transform='Standard'
for i in (37,38,58):
 S.frame_set(i);S.render.filepath=os.path.abspath('ResourceEdit/PlayerModel/Work/Frame'+str(i)+'.png');b.ops.render.render(write_still=True)
