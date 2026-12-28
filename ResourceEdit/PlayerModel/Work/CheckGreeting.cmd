call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"
cl /nologo /MT /EHsc /IProject\Lib\DxLib ResourceEdit\PlayerModel\Work\CheckGreeting.cpp /FoResourceEdit\PlayerModel\Work\CheckGreeting.obj /FeResourceEdit\PlayerModel\Work\CheckGreeting.exe /link /LIBPATH:Project\Lib\DxLib
if not errorlevel 1 ResourceEdit\PlayerModel\Work\CheckGreeting.exe

