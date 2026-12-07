@echo off
rem Запуск транслятора: конфигурация читается из stdin, YAML - в stdout.
chcp 65001 >nul
setlocal
python "%~dp0src\main.py" %*
