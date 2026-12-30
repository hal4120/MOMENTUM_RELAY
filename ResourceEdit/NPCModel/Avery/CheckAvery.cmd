call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"
cl /nologo /MT /EHsc /IProject\Lib\DxLib ResourceEdit\NPCModel\Avery\CheckAvery.cpp /FoResourceEdit\NPCModel\Avery\CheckAvery.obj /FeResourceEdit\NPCModel\Avery\CheckAvery.exe /link /LIBPATH:Project\Lib\DxLib
if not errorlevel 1 ResourceEdit\NPCModel\Avery\CheckAvery.exe


