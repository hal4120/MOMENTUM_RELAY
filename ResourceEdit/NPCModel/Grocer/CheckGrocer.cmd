call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"
cl /nologo /MT /EHsc /IProject\Lib\DxLib ResourceEdit\NPCModel\Grocer\CheckGrocer.cpp /FoResourceEdit\NPCModel\Grocer\CheckGrocer.obj /FeResourceEdit\NPCModel\Grocer\CheckGrocer.exe /link /LIBPATH:Project\Lib\DxLib
if not errorlevel 1 ResourceEdit\NPCModel\Grocer\CheckGrocer.exe
