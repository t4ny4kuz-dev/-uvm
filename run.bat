@echo off
set tool=%1
shift
set args=
:loop
if "%~1"=="" goto run
set args=%args% %1
shift
goto loop
:run
python "%~dp0src\%tool%.py"%args%
