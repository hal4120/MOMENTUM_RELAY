import os
s=open(os.path.join(os.path.dirname(__file__),'NPC_Meshy_Prompt_JP.txt'),encoding='utf-8-sig').read()
exec(s[s.index('import bpy'):s.index('【6')])
print(len(A.bones),act.name,act.frame_range[:])
