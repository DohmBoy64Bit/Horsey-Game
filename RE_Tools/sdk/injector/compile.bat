@echo off
echo === Building Injector ===
echo.

set VSPATH=C:\Program Files\Microsoft Visual Studio\2022\Community
call "%VSPATH%\Common7\Tools\VsDevCmd.bat" -arch=x64

if errorlevel 1 (
    echo Failed to initialize VS
    pause
    exit /b 1
)

cd /d "E:\games\Horsey Game\RE_Tools\sdk\injector"

echo Compiling injector.cpp...
cl /EHsc injector.cpp /Fe:injector.exe /MD /NOLOGO

if errorlevel 1 (
    echo.
    echo === BUILD FAILED ===
    pause
    exit /b 1
)

echo.
echo === BUILD SUCCEEDED ===
echo Output: injector.exe
dir injector.exe
pause