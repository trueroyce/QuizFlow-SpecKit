@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "PYTHONUTF8=1"
set "LAN="
set "BUILD="
:options
if "%~1"=="" goto preflight
if /i "%~1"=="--lan" (
  set "LAN=--lan"
  shift
  goto options
)
if /i "%~1"=="--build" (
  set "BUILD=--build"
  shift
  goto options
)
echo Usage: start-quizflow.cmd [--lan] [--build]
exit /b 2

:preflight
if defined QUIZFLOW_PG_BIN set "PATH=%QUIZFLOW_PG_BIN%;%PATH%"
pushd "%~dp0backend" || (
  echo QuizFlow backend folder not found. Keep this launcher at the repository root.
  set "RESULT=2"
  goto finish
)
for %%T in (uv.exe node.exe npm.cmd initdb.exe pg_ctl.exe) do (
  where.exe /q %%T || (
    echo Missing %%T. See Windows setup in README.md.
    echo For PostgreSQL, add its bin folder to PATH or set QUIZFLOW_PG_BIN.
    set "RESULT=2"
    goto leave_backend
  )
)

echo Teacher: http://127.0.0.1:8000/teacher
echo Student: http://127.0.0.1:8000/
echo Keep this window open; press Ctrl+C to stop QuizFlow.
uv.exe run --locked python scripts/run_local.py %BUILD% %LAN%
set "RESULT=%ERRORLEVEL%"

:leave_backend
popd
:finish
if not "%RESULT%"=="0" if not defined QUIZFLOW_NO_PAUSE pause
exit /b %RESULT%
