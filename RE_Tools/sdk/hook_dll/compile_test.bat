@echo off
set VSPATH=C:\Program Files\Microsoft Visual Studio\2022\Community
call "%VSPATH%\Common7\Tools\VsDevCmd.bat" -arch=x64
cd /d "E:\games\Horsey Game\RE_Tools\sdk\hook_dll"
cl /LD /EHsc test_hook.cpp /Fe:test_hook.dll /MD /link /DLL
pause