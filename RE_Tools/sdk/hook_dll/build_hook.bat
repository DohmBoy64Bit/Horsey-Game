@echo off
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.43.34808\bin\Hostx64\x64\vcvars64.bat"
cd /d "E:\games\Horsey Game\RE_Tools\sdk\hook_dll"
cl /LD /EHsc game_loop_hook.cpp /Fe:hook.dll /MD
if errorlevel 1 goto error
echo Build succeeded!
goto end

:error
echo Build failed!

:end
pause