call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"
cl /nologo /MT /EHsc /IProject\Lib\DxLib ResourceEdit\NPCModel\Marlow\CheckMarlow.cpp /FoResourceEdit\NPCModel\Marlow\CheckMarlow.obj /FeResourceEdit\NPCModel\Marlow\CheckMarlow.exe /link /LIBPATH:Project\Lib\DxLib
if not errorlevel 1 ResourceEdit\NPCModel\Marlow\CheckMarlow.exe

