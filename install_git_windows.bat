@echo off
REM Script para instalar Git en Windows
REM Requiere: acceso administrativo

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║                   INSTALADOR DE GIT WINDOWS                ║
echo ║             Para AI Business Analyst Assistant             ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

REM Verificar si PowerShell está disponible
where powershell >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo ✅ PowerShell encontrado
    powershell -Command "Start-Process powershell -Verb RunAs -ArgumentList 'choco install git -y'" 2>nul
    if %ERRORLEVEL% EQU 0 (
        echo ✅ Git instalado con Chocolatey
        goto :END
    )
)

REM Si Chocolatey no está disponible, mostrar opciones manuales
echo.
echo ❌ No se pudo instalar Git automáticamente.
echo.
echo OPCIONES:
echo.
echo 1. Descargar e instalar manualmente:
echo    → https://git-scm.com/download/win
echo    → Ejecuta el instalador y sigue los pasos por defecto
echo    → Reinicia PowerShell después
echo.
echo 2. Usar PowerShell Package Manager (si lo tienes):
echo    → winget install Git.Git
echo.
echo 3. Usar Chocolatey (si lo tienes):
echo    → choco install git -y
echo.
echo Después de instalar, ejecuta:
echo    python push_to_github.py
echo.

:END
pause
