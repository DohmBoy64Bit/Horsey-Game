@echo off
set VSPATH=C:\Program Files\Microsoft Visual Studio\2022\Community
call "%VSPATH%\Common7\Tools\VsDevCmd.bat" -arch=x64
cd /d "E:\games\Horsey Game\RE_Tools\sdk\hook_dll"
del /f /q mainhook.dll 2>nul
cl /LD /EHsc main_hook.cpp /Fe:mainhook.dll /MD /link /DLL
dir mainhook.dll
pause