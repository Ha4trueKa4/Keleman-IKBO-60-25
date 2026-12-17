@echo off
chcp 65001 >nul <nul
rem Запуск ассемблера и интерпретатора УВМ:
rem   run.bat asm ИСХОДНИК.asm РЕЗУЛЬТАТ.bin [--test]
rem   run.bat vm  ПРОГРАММА.bin ДАМП.json НАЧАЛО:КОНЕЦ
setlocal
rem %~dp0 запоминается до shift: shift сдвигает и %0.
set "HERE=%~dp0"
set "SCRIPT="
if "%~1"=="asm" set "SCRIPT=assembler.py"
if "%~1"=="vm" set "SCRIPT=interpreter.py"
if not defined SCRIPT (
    echo Использование: run.bat asm^|vm АРГУМЕНТЫ... 1>&2
    exit /b 2
)
set "ARGS="
:collect
shift
if "%~1"=="" goto run
set ARGS=%ARGS% %1
goto collect
:run
python "%HERE%src\%SCRIPT%"%ARGS%
