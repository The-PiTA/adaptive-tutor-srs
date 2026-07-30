# Dựng môi trường cho bài toán "Trợ giảng AI thích ứng (SRS + Socratic)".
#
# Clone fork đã customize, tạo venv Python 3.12, cài dependency cho cả
# backend và frontend. Không tự khởi động server — xem hướng dẫn in ra ở cuối.
#
#   .\scripts\setup.ps1                     # clone vào .\workspace
#   .\scripts\setup.ps1 -Root D:\somewhere   # clone vào chỗ khác

param(
    [string]$Root = (Join-Path $PSScriptRoot "..\workspace")
)

$ErrorActionPreference = "Stop"

$FORK_OPENTUTOR = "https://github.com/hoanglong7802/OpenTutor.git"
$FORK_BRANCH    = "vietnamese-adaptation"
$UPSTREAM       = "https://github.com/zijinz456/OpenTutor.git"
$FORK_OBSIDIAN  = "https://github.com/hoanglong7802/obsidian-quiz-generator.git"

function Find-Python312 {
    # tiktoken==0.7.0 is pinned and has no cp314 wheel, so 3.14 cannot build
    # the backend requirements. Prefer an existing 3.12 over the default python.
    $candidates = @()
    if (Get-Command py -ErrorAction SilentlyContinue) {
        $candidates += (py -0p 2>$null | Select-String "3\.12" | ForEach-Object {
            ($_ -split "\s+", 2)[-1].Trim()
        })
    }
    $candidates += "$env:APPDATA\uv\python\cpython-3.12*\python.exe"
    foreach ($c in $candidates) {
        $resolved = Get-Item $c -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($resolved) { return $resolved.FullName }
    }
    return $null
}

New-Item -ItemType Directory -Force -Path $Root | Out-Null
$Root = (Resolve-Path $Root).Path
Write-Host "Workspace: $Root`n"

# --- OpenTutor -------------------------------------------------------------
$openTutor = Join-Path $Root "OpenTutor"
if (-not (Test-Path $openTutor)) {
    Write-Host "Cloning OpenTutor ($FORK_BRANCH)..."
    git clone --branch $FORK_BRANCH --depth 1 $FORK_OPENTUTOR $openTutor
    git -C $openTutor remote add upstream $UPSTREAM
} else {
    Write-Host "OpenTutor already present, skipping clone."
}

$envFile = Join-Path $openTutor ".env"
if (-not (Test-Path $envFile)) {
    Copy-Item (Join-Path $openTutor ".env.example") $envFile
    Write-Host "Created .env from .env.example"
}

$python312 = Find-Python312
if (-not $python312) {
    Write-Warning @"
Khong tim thay Python 3.12. Backend requirements pin tiktoken==0.7.0, khong co
wheel cho 3.14 -> pip se co build tu source va that bai.
Cai bang:  winget install --id Python.Python.3.12
Roi chay lai script nay.
"@
} else {
    Write-Host "Using $python312"
    $venv = Join-Path $openTutor "apps\api\.venv"
    if (-not (Test-Path $venv)) { & $python312 -m venv $venv }
    $venvPy = Join-Path $venv "Scripts\python.exe"
    & $venvPy -m pip install --upgrade pip
    & $venvPy -m pip install -r (Join-Path $openTutor "apps\api\requirements-core.txt")
    & $venvPy -m pip install pytest pytest-cov pytest-asyncio
}

Write-Host "`nInstalling frontend deps..."
Push-Location (Join-Path $openTutor "apps\web")
npm install
Pop-Location

# --- Obsidian plugin -------------------------------------------------------
$obsidian = Join-Path $Root "obsidian-quiz-generator"
if (-not (Test-Path $obsidian)) {
    Write-Host "`nCloning obsidian-quiz-generator..."
    git clone --depth 1 $FORK_OBSIDIAN $obsidian
}
Push-Location $obsidian
npm install
npm run build
Pop-Location

# --- Bat cac co thu nghiem SRS / adaptive ---------------------------------
$flags = @(
    "ENABLE_EXPERIMENTAL_LOOM",
    "ENABLE_EXPERIMENTAL_LECTOR",
    "ENABLE_EXPERIMENTAL_CAT"
)
$envText = Get-Content $envFile -Raw
foreach ($f in $flags) {
    if ($envText -match "(?m)^$f=") {
        $envText = $envText -replace "(?m)^$f=false", "$f=true"
    } else {
        $envText += "`n$f=true"
    }
}
Set-Content -Path $envFile -Value $envText -Encoding utf8
Write-Host "`nDa bat: $($flags -join ', ')"
Write-Host "Kiem tra sau khi khoi dong backend:  curl http://localhost:8000/api/features"

# --- Next steps -----------------------------------------------------------
Write-Host @"

Done.

Chay backend + frontend (hai cua so rieng):
  cd "$openTutor\apps\api";  .\.venv\Scripts\Activate.ps1;  uvicorn main:app --reload --port 8000
  cd "$openTutor\apps\web";  npm run dev

  Backend  http://localhost:8000        API docs  http://localhost:8000/docs
  Frontend http://localhost:3001

LLM: .env dat LLM_PROVIDER=ollama, LLM_MODEL=llama3.2:3b.
  - Mien phi, chay may:  cai Ollama (https://ollama.com) roi 'ollama pull llama3.2:3b'
  - Chat luong cao hon:  dien GEMINI_API_KEY / OPENAI_API_KEY vao .env va doi LLM_PROVIDER
  - GPU <= 6GB: dung model <= 4B. Model 14B tran VRAM se timeout.
    Neu can, tang LLM_READ_TIMEOUT_SECONDS trong .env.

Plugin Obsidian: copy main.js, manifest.json, styles.css tu
  $obsidian
vao <vault>\.obsidian\plugins\quiz-generator\ roi bat trong Community plugins.
"@
