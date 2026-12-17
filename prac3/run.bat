@echo off
chcp 65001 >nul <nul
rem Запуск транслятора: конфигурация читается из stdin, YAML - в stdout.
setlocal
python "%~dp0src\main.py" %*
