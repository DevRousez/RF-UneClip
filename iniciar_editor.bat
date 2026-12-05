@echo off
title Editor de Videos Infantiles 3D - YouTube Shorts & TikTok
cd /d "%~dp0"

echo =====================================================================
echo  Iniciando Interfaz Grafica de Video Studio Kids (9:16 Shorts)
echo =====================================================================
echo.

REM Cerrar automaticamente cualquier instancia previa ocupando el puerto 8765
for /f "tokens=5" %%a in ('netstat -ano 2^>nul ^| findstr ":8765 " ^| findstr "LISTENING"') do (
    echo Cerrando instancia previa del servidor en puerto 8765 - PID %%a...
    taskkill /F /PID %%a >nul 2>&1
)

python gui_app.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo -----------------------------------------------------------------
    echo Ocurrio un error al iniciar el editor. Revisa el mensaje arriba.
    echo Si te falta FFmpeg, puedes instalarlo ejecutando: descargar_ffmpeg.bat
    echo -----------------------------------------------------------------
    pause
)
