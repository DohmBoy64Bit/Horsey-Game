@echo off
set VSPATH=C:\Program Files\Microsoft Visual Studio\2022\Community
call "%VSPATH%\Common7\Tools\VsDevCmd.bat" -arch=x64
cd /d "E:\games\Horsey Game\RE_Tools\sdk\injector"
del /f /q launcher.exe 2>nul
cl /EHsc launcher.cpp /Fe:launcher.exe /MD /link shell32.lib
dir launcher.exe
pause