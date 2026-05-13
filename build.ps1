# build.ps1 — Empacota o app para distribuição no Windows 11
# Uso: .\build.ps1
# Pré-requisito: estar no venv com as dependências instaladas.

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "═══════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "   BUILD · Gestão de Usuários · Windows 11  " -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# ── 1. Localiza o pacote customtkinter ────────────────────────────────────────
Write-Host "🔍 Localizando customtkinter..." -ForegroundColor Yellow
$ctk_location = python -c "import customtkinter; import os; print(os.path.dirname(customtkinter.__file__))"
if (-not $ctk_location) {
    Write-Error "customtkinter não encontrado. Execute: pip install customtkinter"
    exit 1
}
Write-Host "   Encontrado em: $ctk_location" -ForegroundColor Green

# ── 2. Limpa builds anteriores ────────────────────────────────────────────────
Write-Host ""
Write-Host "🧹 Limpando builds anteriores..." -ForegroundColor Yellow
Remove-Item -Recurse -Force -ErrorAction SilentlyContinue ".\dist"
Remove-Item -Recurse -Force -ErrorAction SilentlyContinue ".\build"
Remove-Item -Force -ErrorAction SilentlyContinue ".\main.spec"
Write-Host "   Pronto." -ForegroundColor Green

# ── 3. Executa PyInstaller ────────────────────────────────────────────────────
Write-Host ""
Write-Host "📦 Empacotando com PyInstaller..." -ForegroundColor Yellow
Write-Host ""

pyinstaller `
    --noconfirm `
    --onedir `
    --windowed `
    --name "GestaoUsuarios" `
    --add-data "$ctk_location;customtkinter/" `
    main.py

# ── 4. Verifica resultado ─────────────────────────────────────────────────────
if (Test-Path ".\dist\GestaoUsuarios\GestaoUsuarios.exe") {
    Write-Host ""
    Write-Host "✅ Build concluído com sucesso!" -ForegroundColor Green
    Write-Host ""
    Write-Host "📁 Pasta de distribuição:" -ForegroundColor Cyan
    Write-Host "   .\dist\GestaoUsuarios\" -ForegroundColor White
    Write-Host ""
    Write-Host "▶️  Para testar agora:" -ForegroundColor Cyan
    Write-Host "   .\dist\GestaoUsuarios\GestaoUsuarios.exe" -ForegroundColor White
    Write-Host ""
    Write-Host "📤 Para entregar ao cliente:" -ForegroundColor Cyan
    Write-Host "   Compacte a pasta .\dist\GestaoUsuarios\ em um .zip" -ForegroundColor White
    Write-Host "   e envie ao cliente. Não é necessário instalar Python." -ForegroundColor White
} else {
    Write-Error "❌ Build falhou. Verifique os logs acima."
}
