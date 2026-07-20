@echo off
REM ============================================================
REM  Doble clic aqui para abrir la TIENDA
REM ============================================================
cd /d "%~dp0"
python main.py
if errorlevel 1 (
  echo.
  echo Hubo un problema. Tome captura de pantalla y avisarle a ___.
  pause
)
