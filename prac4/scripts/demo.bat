@echo off
chcp 65001 >nul <nul
rem Демонстрация: ассемблирование и выполнение всех примеров.
rem Двоичные файлы и дампы памяти складываются в каталог out\.
setlocal
set "ROOT=%~dp0.."
set "OUT=%ROOT%\out"
if not exist "%OUT%" mkdir "%OUT%"

echo === Тесты спецификации УВМ ===
call "%ROOT%\run.bat" asm "%ROOT%\examples\spec_test.asm" "%OUT%\spec_test.bin" --test || exit /b 1

call :demo copy_array "%ROOT%\examples\copy_array.asm" 200:207 || exit /b 1
call :demo sgn_test "%ROOT%\examples\sgn_test.asm" 310:315 || exit /b 1
call :demo temperatures "%ROOT%\examples\task\temperatures.asm" 1000:1008 || exit /b 1
call :demo balance "%ROOT%\examples\task\balance.asm" 2000:2008 || exit /b 1
call :demo extremes "%ROOT%\examples\task\extremes.asm" 8388000:8388008 || exit /b 1
exit /b 0

:demo
echo.
echo === %~1.asm, дамп %~3 ===
call "%ROOT%\run.bat" asm %2 "%OUT%\%~1.bin" || exit /b 1
call "%ROOT%\run.bat" vm "%OUT%\%~1.bin" "%OUT%\%~1.json" %~3 || exit /b 1
type "%OUT%\%~1.json"
echo.
exit /b 0
