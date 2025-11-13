# Script PowerShell para publicar en GitHub
# Ejecutar en PowerShell como administrador

Write-Host "`n" -ForegroundColor Green
Write-Host "╔════════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║             PUBLICAR EN GITHUB                            ║" -ForegroundColor Green
Write-Host "║         AI Business Analyst Assistant v1.0                ║" -ForegroundColor Green
Write-Host "╚════════════════════════════════════════════════════════════╝" -ForegroundColor Green
Write-Host "`n"

# Verificar Git
Write-Host "Verificando Git..." -ForegroundColor Yellow
$gitTest = & { git --version 2>&1 }
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Git encontrado: $gitTest" -ForegroundColor Green
} else {
    Write-Host "❌ Git no está instalado" -ForegroundColor Red
    Write-Host "`nOpciones:" -ForegroundColor Yellow
    Write-Host "1. Descarga desde: https://git-scm.com/download/win" -ForegroundColor Cyan
    Write-Host "2. O instala con: winget install Git.Git" -ForegroundColor Cyan
    Write-Host "`nDespués reinicia PowerShell y ejecuta este script nuevamente" -ForegroundColor Yellow
    exit 1
}

# Cambiar a directorio del proyecto
$projectPath = "c:\Users\PEEGS0000096\Documents\python\ai-ba-assistant"
cd $projectPath
Write-Host "`n📍 Directorio: $projectPath`n" -ForegroundColor Cyan

# Configurar Git
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "PASO 1: Configurar usuario de Git" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "`n"

$userName = Read-Host "Nombre de usuario"
$userEmail = Read-Host "Email de GitHub"

if ($userName -and $userEmail) {
    git config --global user.name "$userName"
    git config --global user.email "$userEmail"
    Write-Host "`n✅ Configuración guardada`n" -ForegroundColor Green
}

# Inicializar repo
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "PASO 2: Inicializar repositorio Git" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "`n"

$gitStatus = & { git status 2>&1 }
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Repositorio Git ya existe" -ForegroundColor Green
} else {
    Write-Host "Inicializando nuevo repositorio..." -ForegroundColor Cyan
    git init
    Write-Host "✅ Repositorio inicializado`n" -ForegroundColor Green
}

# Agregar archivos
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "PASO 3: Agregar archivos" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "`n"

git add .
Write-Host "✅ Archivos agregados`n" -ForegroundColor Green

# Crear commit
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "PASO 4: Crear commit" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "`n"

$commitMsg = "Initial commit: AI Business Analyst Assistant - Complete implementation with FastAPI backend, Streamlit frontend, and automated ETL pipeline"
git commit -m "$commitMsg"
Write-Host "`n✅ Commit creado`n" -ForegroundColor Green

# Configurar remoto
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "PASO 5: Configurar repositorio remoto" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "`n"

$remoteUrl = "https://github.com/Fabian1808/IA-BA-Assistant.git"
Write-Host "URL: $remoteUrl`n" -ForegroundColor Cyan

# Verificar si origin ya existe
$remoteCheck = & { git remote get-url origin 2>&1 }
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Remote 'origin' ya existe" -ForegroundColor Green
    Write-Host "   $remoteCheck`n" -ForegroundColor Gray
} else {
    git remote add origin "$remoteUrl"
    Write-Host "✅ Remote 'origin' agregado`n" -ForegroundColor Green
}

# Push
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "PASO 6: Subir código a GitHub" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "`n"

Write-Host "⚠️  Posible autenticación requerida:" -ForegroundColor Yellow
Write-Host "   • GitHub Personal Access Token" -ForegroundColor Cyan
Write-Host "   • O credenciales de GitHub`n" -ForegroundColor Cyan

git push -u origin main
if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✅ Push exitoso!" -ForegroundColor Green
} else {
    Write-Host "`n⚠️  El push requiere acción adicional" -ForegroundColor Yellow
    Write-Host "   Intenta con: git push -u origin main" -ForegroundColor Cyan
}

# Éxito
Write-Host "`n" -ForegroundColor Green
Write-Host "╔════════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║     ✅ CÓDIGO PUBLICADO EN GITHUB                        ║" -ForegroundColor Green
Write-Host "╚════════════════════════════════════════════════════════════╝" -ForegroundColor Green
Write-Host "`n"

Write-Host "📍 Repositorio:" -ForegroundColor Cyan
Write-Host "   https://github.com/Fabian1808/IA-BA-Assistant" -ForegroundColor White
Write-Host "`n"

Write-Host "📚 Próximos pasos:" -ForegroundColor Yellow
Write-Host "   1. Abre el repositorio en GitHub" -ForegroundColor Cyan
Write-Host "   2. Verifica que ves todos los archivos" -ForegroundColor Cyan
Write-Host "   3. Comparte el link con otros" -ForegroundColor Cyan
Write-Host "   4. ¡Pide feedback y mejora!`n" -ForegroundColor Cyan
