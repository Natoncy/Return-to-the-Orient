@echo off
rem Builds out\version.dll (x64): AI settle diagnostics, see ai_settle_diag.cpp. TEST ONLY.
setlocal
cd /d "%~dp0"
set "VSWHERE=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
set "VSTMP=%TEMP%\ai_settle_diag_vsdir.txt"
set "VSDIR="
"%VSWHERE%" -all -latest -prerelease -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath > "%VSTMP%" 2>nul
set /p VSDIR=<"%VSTMP%"
del "%VSTMP%" 2>nul
if not defined VSDIR (
    echo Visual Studio with the C++ x64 tools was not found.
    exit /b 1
)
call "%VSDIR%\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
if not exist out mkdir out
cl /nologo /O2 /MT /W4 /EHsc /GS /DUNICODE /D_UNICODE /Fo:out\ /c ai_settle_diag.cpp || exit /b 1
link /nologo /DLL /MACHINE:X64 /OUT:out\version.dll out\ai_settle_diag.obj kernel32.lib user32.lib || exit /b 1
echo Built out\version.dll
