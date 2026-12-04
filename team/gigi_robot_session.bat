@echo off
REM Team Compass: run the Gigi robot checks from a Windows laptop.
REM Uses the code downloaded by run_gigi_laptop_test.bat (%USERPROFILE%\gigi-test\gigi-core)
REM and Windows' built-in ssh/scp. Gigi must be paired over Bluetooth first.
setlocal EnableDelayedExpansion
set "ROOT=%USERPROFILE%\gigi-test"
set "CODE=%ROOT%\gigi-core"
set "PY=%ROOT%\.venv\Scripts\python.exe"
set "SSHO=-p 2222 -o StrictHostKeyChecking=accept-new"
set "HOST=orangepi@127.0.0.1"
set "REMOTE=export DISPLAY=:0; [ -f ~/.Xauthority ] && export XAUTHORITY=~/.Xauthority; cd ~/Code/gigi && .venv/bin/python tools/sp_pause_alive.py;"

if not exist "%CODE%\tools\bt_ssh.py" (
  echo Run run_gigi_laptop_test.bat once first, so the latest code is downloaded.
  pause
  exit /b 1
)
where ssh >nul 2>nul || (echo Windows ssh is missing: Settings ^> Apps ^> Optional features ^> add "OpenSSH Client". & pause & exit /b 1)

if not exist "%ROOT%\robot_name.txt" (
  set /p RNAME="Gigi's Bluetooth name (for example gigi-847): "
  > "%ROOT%\robot_name.txt" echo !RNAME!
)
set /p RNAME=<"%ROOT%\robot_name.txt"

:menu
cls
echo ===== Gigi robot session (%RNAME%) =====
echo  1  Start the Bluetooth bridge (opens a window; keep it open)
echo  2  Set up an SSH key (asks Gigi's password once, then never again)
echo  3  Deploy our code to Gigi
echo  4  Setup checks: calibration, code version, I2C devices
echo  5  Servo directions (answer y/n; prints settings for Varuna)
echo  6  Voice: Gigi says every scenario line
echo  7  Screen: show the faces
echo  8  Microphone: 3 listening tries
echo  9  Full demo session (voice wake + Enter; logs to ~/sp_logs)
echo 10  Full demo session, keyboard only (Enter to wake)
echo 11  IR sensor: install library and show distances
echo 12  Copy the session logs to this laptop, then delete them on Gigi
echo  0  Quit
echo.
set "OPT="
set /p OPT="Choose: "
cd /d "%CODE%"

if "%OPT%"=="1" (
  start "Gigi Bluetooth bridge - keep open" cmd /k "%PY%" tools\bt_ssh.py --name %RNAME% --auto-enable
  echo Bridge window opened. If it shows an error, send it to Claude.
  pause & goto menu
)
if "%OPT%"=="2" (
  REM A Gigi-only key with no passphrase, so a personal key with a passphrase never gets in the way.
  if not exist "%USERPROFILE%\.ssh" mkdir "%USERPROFILE%\.ssh"
  if not exist "%USERPROFILE%\.ssh\id_gigi.pub" ssh-keygen -t ed25519 -N "" -C gigi -f "%USERPROFILE%\.ssh\id_gigi"
  findstr /c:"id_gigi" "%USERPROFILE%\.ssh\config" >nul 2>nul || (echo.& echo Host 127.0.0.1& echo   IdentityFile ~/.ssh/id_gigi& echo   IdentitiesOnly yes)>> "%USERPROFILE%\.ssh\config"
  type "%USERPROFILE%\.ssh\id_gigi.pub" | ssh %SSHO% -o PubkeyAuthentication=no %HOST% "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"
  echo Done. Gigi should not ask for a password any more.
  pause & goto menu
)
if "%OPT%"=="3" (
  scp -P 2222 -r src\gigi\activities\social_practice orangepi@127.0.0.1:/home/orangepi/Code/gigi/src/gigi/activities/
  scp -P 2222 tools\sp_robot_check.py tools\sp_try_runner.py tools\sp_pause_alive.py orangepi@127.0.0.1:/home/orangepi/Code/gigi/tools/
  echo Copying the flat robot face ^(engine entry, sprites, full frames^) ...
  scp -P 2222 src\gigi\expression\face_definitions.py orangepi@127.0.0.1:/home/orangepi/Code/gigi/src/gigi/expression/
  scp -P 2222 -r Assets\face\flat orangepi@127.0.0.1:/home/orangepi/Code/gigi/Assets/face/
  for %%F in ("Assets\face\flat face.*.png") do scp -P 2222 "%%F" "orangepi@127.0.0.1:/home/orangepi/Code/gigi/Assets/face/"
  echo Deployed.
  pause & goto menu
)
if "%OPT%"=="4" (
  ssh %SSHO% %HOST% "cd ~/Code/gigi; echo '--- code version'; git log -1 --oneline; echo '--- calibration'; grep -o 'system_calibrated[^,}]*' motorData_calibrated.json || echo 'NOT CALIBRATED - run: gigi calibrate'; echo '--- python'; ls .venv/bin/python || echo 'NO .venv FOUND'; echo '--- I2C: 29 is the IR sensor, 40 is the servo board'; for b in 3 1 5; do echo bus $b; sudo -n i2cdetect -y $b 2>/dev/null | grep -E ' 29 | 40 ' || true; done"
  pause & goto menu
)
if "%OPT%"=="5" ( ssh %SSHO% -t %HOST% "%REMOTE% .venv/bin/python tools/sp_robot_check.py directions" & pause & goto menu )
if "%OPT%"=="6" ( ssh %SSHO% -t %HOST% "%REMOTE% .venv/bin/python tools/sp_robot_check.py lines" & pause & goto menu )
if "%OPT%"=="7" ( ssh %SSHO% -t %HOST% "%REMOTE% .venv/bin/python tools/sp_robot_check.py faces" & pause & goto menu )
if "%OPT%"=="8" ( ssh %SSHO% -t %HOST% "%REMOTE% .venv/bin/python tools/sp_robot_check.py mic" & pause & goto menu )
if "%OPT%"=="9" ( ssh %SSHO% -t %HOST% "%REMOTE% .venv/bin/python src/gigi/activities/social_practice/social_practice.py --log ~/sp_logs" & pause & goto menu )
if "%OPT%"=="10" ( ssh %SSHO% -t %HOST% "%REMOTE% .venv/bin/python src/gigi/activities/social_practice/social_practice.py --keyboard-only --log ~/sp_logs" & pause & goto menu )
if "%OPT%"=="11" ( ssh %SSHO% -t %HOST% "%REMOTE% .venv/bin/pip install vl53l1x && .venv/bin/python tools/sp_robot_check.py sensor" & pause & goto menu )
if "%OPT%"=="12" (
  if not exist "%ROOT%\results\robot" mkdir "%ROOT%\results\robot"
  scp -P 2222 "orangepi@127.0.0.1:sp_logs/*.json" "%ROOT%\results\robot" && ssh %SSHO% %HOST% "rm -rf ~/sp_logs"
  echo Logs copied to %ROOT%\results\robot
  pause & goto menu
)
if "%OPT%"=="0" exit /b 0
goto menu
