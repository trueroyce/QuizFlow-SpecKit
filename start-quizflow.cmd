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
for %%T in (uv.exe node.exe npm.cmd) do (
  where.exe /q %%T || (
    echo QuizFlow cannot start: %%T is not available.
    echo See Windows setup in README.md for Python 3.11, uv and Node.js 24 with npm.
    echo After installation, reopen the terminal or sign out and back in before double-clicking.
    set "RESULT=2"
    goto finish
  )
)
if defined QUIZFLOW_PG_BIN goto configured_postgres
where.exe /q initdb.exe && where.exe /q pg_ctl.exe && goto launch
if defined ProgramW6432 call :find_postgres "%ProgramW6432%\PostgreSQL\18\bin"
if defined ProgramFiles if not defined QUIZFLOW_PG_BIN call :find_postgres "%ProgramFiles%\PostgreSQL\18\bin"
if not defined QUIZFLOW_PG_BIN goto missing_postgres

:configured_postgres
if not exist "%QUIZFLOW_PG_BIN%\initdb.exe" goto missing_postgres
if not exist "%QUIZFLOW_PG_BIN%\pg_ctl.exe" goto missing_postgres
set "PATH=%QUIZFLOW_PG_BIN%;%PATH%"
goto launch

:missing_postgres
echo QuizFlow cannot start: PostgreSQL tools were not found.
if defined QUIZFLOW_PG_BIN echo Check the folder set in QUIZFLOW_PG_BIN.
echo Find the PostgreSQL bin folder that contains initdb.exe and pg_ctl.exe.
echo In Windows, open Edit environment variables for your account.
echo Add or correct the user variable QUIZFLOW_PG_BIN with the full path to that bin folder.
echo Then reopen the terminal or sign out and back in before double-clicking again.
echo See Windows setup in README.md for details.
set "RESULT=2"
goto finish

:launch
pushd "%~dp0backend" || (
  echo QuizFlow backend folder not found. Keep this launcher at the repository root.
  set "RESULT=2"
  goto finish
)
echo Starting QuizFlow. The first run may take a few minutes.
echo Keep this window open. The teacher link appears when the server is ready.
uv.exe run --locked python scripts/run_local.py %BUILD% %LAN%
set "RESULT=%ERRORLEVEL%"
popd

:finish
if not "%RESULT%"=="0" if not defined QUIZFLOW_NO_PAUSE pause
exit /b %RESULT%

:find_postgres
if exist "%~1\initdb.exe" if exist "%~1\pg_ctl.exe" set "QUIZFLOW_PG_BIN=%~1"
exit /b 0
