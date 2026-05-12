@echo off
echo === Building Hook DLL ===
echo.

set VSPATH=C:\Program Files\Microsoft Visual Studio\2022\Community
call "%VSPATH%\Common7\Tools\VsDevCmd.bat" -arch=x64

if errorlevel 1 (
    echo Failed to initialize VS
    pause
    exit /b 1
)

cd /d "E:\games\Horsey Game\RE_Tools\sdk\hook_dll"

echo Compiling game_loop_hook.cpp...
cl /LD /EHsc game_loop_hook.cpp /Fe:hook.dll /MD /link /DLL /NOLOGO

if errorlevel 1 (
    echo.
    echo === BUILD FAILED ===
    pause
    exit /b 1
)

echo.
echo === BUILD SUCCEEDED ===
echo Output: hook.dll
dir hook.dll
pause