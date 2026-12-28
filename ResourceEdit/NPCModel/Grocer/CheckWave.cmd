call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"
cl /nologo /MT /EHsc /IProject\Lib\DxLib ResourceEdit\NPCModel\Grocer\CheckWave.cpp /FoResourceEdit\NPCModel\Grocer\CheckWave.obj /FeResourceEdit\NPCModel\Grocer\CheckWave.exe /link /LIBPATH:Project\Lib\DxLib
if not errorlevel 1 ResourceEdit\NPCModel\Grocer\CheckWave.exe

