@echo off
rem Демонстрация: трансляция всех примеров и вывод ошибок.
chcp 65001 >nul
setlocal
set "ROOT=%~dp0.."
for %%F in ("%ROOT%\examples\*.conf") do (
  echo ===== %%~nxF =====
  python "%ROOT%\src\main.py" < "%%F"
  echo.
)
for %%F in ("%ROOT%\examples\errors\*.bad") do (
  echo ===== %%~nxF =====
  python "%ROOT%\src\main.py" < "%%F" 2>&1
  call echo exit code: %%ERRORLEVEL%%
)
