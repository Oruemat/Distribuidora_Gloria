@echo off
REM Script para configurar tarea programada en Windows

SET TASK_NAME=GloriaResumenEjecutivo
SET SCRIPT_PATH=%~dp0run_weekly.py
SET PYTHON_PATH=python

echo ============================================
echo Configurando Tarea Programada
echo ============================================
echo.

REM Eliminar tarea existente si existe
schtasks /Delete /TN "%TASK_NAME%" /F 2>nul

REM Crear nueva tarea - Ejecutar cada lunes a las 08:00
schtasks /Create /TN "%TASK_NAME%" /TR "\"%PYTHON_PATH%\" \"%SCRIPT_PATH%\"" /SC WEEKLY /D MON /ST 08:00 /RU SYSTEM

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ============================================
    echo Tarea programada creada exitosamente
    echo Nombre: %TASK_NAME%
    echo Frecuencia: Cada Lunes a las 08:00
    echo ============================================
) else (
    echo.
    echo ERROR: No se pudo crear la tarea programada
    echo Ejecute este script como Administrador
)

echo.
pause
