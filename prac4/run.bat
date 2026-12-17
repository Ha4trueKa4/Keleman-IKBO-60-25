@echo off
chcp 65001 >nul <nul
rem Запуск ассемблера УВМ: run.bat ИСХОДНИК.asm РЕЗУЛЬТАТ.bin [--test]
setlocal
python "%~dp0src\assembler.py" %*
