@echo off
REM One-click Gigi laptop test for Team Compass (Windows).
REM Downloads the core branch, installs Gigi in its own environment, and runs
REM the Social Practice runner demo with your microphone and speakers.
REM Servos are simulated on a laptop. Results: %USERPROFILE%\gigi-test\results
setlocal
set "ROOT=%USERPROFILE%\gigi-test"
if not exist "%ROOT%" mkdir "%ROOT%"
cd /d "%ROOT%"

echo.
echo [1/4] Downloading the latest core branch...
curl -L -o core.zip https://github.com/pratham-mody/gigi/archive/refs/heads/core.zip || goto :fail
if exist gigi-core rmdir /s /q gigi-core
tar -xf core.zip || goto :fail
cd gigi-core

if exist "%ROOT%\.venv\Scripts\python.exe" goto :installed
echo.
echo [2/4] Creating a Python environment in %ROOT%\.venv ...
set "PYEXE="
for %%V in (3.11 3.12 3.10) do (
  if not defined PYEXE (
    py -%%V -c "import sys" >nul 2>nul && set "PYEXE=py -%%V"
  )
)
if not defined PYEXE set "PYEXE=python"
echo Using: %PYEXE%
%PYEXE% -m venv "%ROOT%\.venv" || goto :fail

echo.
echo [3/4] Installing Gigi (10 to 20 minutes the first time)...
"%ROOT%\.venv\Scripts\python.exe" tools\sp_setup_windows.py || goto :fail
goto :run

:installed
echo.
echo [2/4] Environment already exists, adding any missing packages...
"%ROOT%\.venv\Scripts\python.exe" tools\sp_setup_windows.py --update || goto :fail

:run
echo.
echo [4/4] Choose a test:
echo   1 = short demo (2 questions, checks voice, face and listening)
echo   2 = full session (Gigi sleeps; say "Hi Gigi" or press Enter to wake it,
echo       pick a scenario, then say "no" at the end to finish)
set "CHOICE=1"
set /p CHOICE="Type 1 or 2 and press Enter: "
echo.
echo A face window opens; Gigi will talk to you. Answer out loud like a student.
echo Stay silent once to test the "no rush" line.
echo.
if not exist "%ROOT%\results" mkdir "%ROOT%\results"
if "%CHOICE%"=="2" (
  "%ROOT%\.venv\Scripts\python.exe" src\gigi\activities\social_practice\social_practice.py --windowed --sessions 1 --log "%ROOT%\results"
) else (
  "%ROOT%\.venv\Scripts\python.exe" tools\sp_try_runner.py --log "%ROOT%\results"
)
echo.
echo Done. Send Pratham's Claude the newest file in %ROOT%\results
echo and say what you saw and heard.
pause
exit /b 0

:fail
echo.
echo Something failed above. Copy the last 20 lines of this window to Claude.
pause
exit /b 1
