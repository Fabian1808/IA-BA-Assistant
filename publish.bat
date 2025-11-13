@echo off
REM Script para publicar en GitHub
REM Requiere: Git instalado

cd /d c:\Users\PEEGS0000096\Documents\python\ai-ba-assistant

echo.
echo =====================================================
echo   PUBLICAR EN GITHUB
echo   AI Business Analyst Assistant v1.0
echo =====================================================
echo.

REM Verificar Git
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Git no esta instalado
    echo.
    echo Descargalo desde: https://git-scm.com/download/win
    echo.
    pause
    exit /b 1
)

echo Verificando Git... OK
echo.

REM Configurar Git
echo Configurando usuario...
set /p userName="Nombre de usuario: "
set /p userEmail="Email: "

if not "%userName%"=="" (
    git config --global user.name "%userName%"
    git config --global user.email "%userEmail%"
    echo Configuracion guardada
    echo.
)

REM Inicializar repo
echo Inicializando repositorio Git...
git init

REM Agregar archivos
echo Agregando archivos...
git add .

REM Commit
echo Creando commit...
git commit -m "Initial commit: AI Business Analyst Assistant - Complete implementation"

REM Remote
echo Configurando repositorio remoto...
git remote add origin https://github.com/Fabian1808/IA-BA-Assistant.git

REM Push
echo.
echo Publicando en GitHub...
echo Posiblemente se te pida autenticacion
echo.
git push -u origin main

if %errorlevel% equ 0 (
    echo.
    echo ✅ EXITO! Codigo publicado en GitHub
    echo.
    echo Repositorio: https://github.com/Fabian1808/IA-BA-Assistant
    echo.
) else (
    echo.
    echo Nota: Posiblemente necesites autenticarte
    echo Intenta nuevamente o abre GitHub manualmente
    echo.
)

pause
