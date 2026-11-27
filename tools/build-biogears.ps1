# Сборка BioGears 8.x из исходников на Windows (MSVC 2022 + vcpkg + CodeSynthesis XSD).
#
#   .\build-biogears.ps1                 # полный цикл: зависимости -> XSD -> configure -> build
#   .\build-biogears.ps1 -SkipDeps       # если vcpkg уже стоит
#   .\build-biogears.ps1 -ConfigureOnly  # только CMake configure (для отладки)
#
# Результат: <repo>\build\biogears-build\... и, при успехе, bg-cli.exe.

[CmdletBinding()]
param(
    [string]$Root = (Split-Path -Parent $PSScriptRoot),
    [string]$Triplet = 'x64-windows',
    [switch]$SkipDeps,
    [switch]$ConfigureOnly,
    [int]$Jobs = 8
)

$ErrorActionPreference = 'Stop'
$build = Join-Path $Root 'build'
$src = Join-Path $build 'biogears-src'
$bld = Join-Path $build 'biogears-build'
$inst = Join-Path $build 'biogears-install'
$vcpkgInstalled = Join-Path $build 'vcpkg_installed'

function Step($msg) { Write-Host "`n=== $msg ===" -ForegroundColor Cyan }

# --- 1. vcpkg ---------------------------------------------------------------
Step 'vcpkg'
$vcpkgRoot = $env:VCPKG_ROOT
if (-not $vcpkgRoot) { $vcpkgRoot = 'C:\vcpkg' }
$vcpkg = Join-Path $vcpkgRoot 'vcpkg.exe'
if (-not (Test-Path $vcpkg)) { throw "vcpkg не найден: $vcpkg (задайте VCPKG_ROOT)" }
Write-Host "vcpkg: $vcpkg"

if (-not $SkipDeps) {
    & $vcpkg install "eigen3:$Triplet" "xerces-c:$Triplet" "dirent:$Triplet" | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "vcpkg install завершился с кодом $LASTEXITCODE" }
}

# --- 2. XSD -----------------------------------------------------------------
Step 'CodeSynthesis XSD'
$xsdRoot = & (Join-Path $PSScriptRoot 'get-xsd.ps1') -Root $Root
if ($xsdRoot -is [array]) { $xsdRoot = $xsdRoot[-1] }
$env:PATH = "$xsdRoot\bin;$env:PATH"

# --- 3. исходники BioGears ---------------------------------------------------
Step 'Исходники BioGears'
if (-not (Test-Path (Join-Path $src 'CMakeLists.txt'))) {
    New-Item -ItemType Directory -Force -Path $build | Out-Null
    $tgz = Join-Path $build 'biogears-src.tar.gz'
    Write-Host 'Качаю trunk с codeload (git clone может падать на schannel)'
    $py = Get-Command python -ErrorAction SilentlyContinue
    if ($py) {
        & $py.Source -c "import urllib.request,sys; urllib.request.urlretrieve(sys.argv[1], sys.argv[2])" `
            'https://codeload.github.com/BioGearsEngine/core/tar.gz/refs/heads/trunk' $tgz
    } else {
        Invoke-WebRequest -Uri 'https://codeload.github.com/BioGearsEngine/core/tar.gz/refs/heads/trunk' -OutFile $tgz
    }
    New-Item -ItemType Directory -Force -Path $src | Out-Null
    & tar.exe -xzf $tgz -C $src --strip-components=1
    if ($LASTEXITCODE -ne 0) { throw 'tar не смог распаковать исходники' }
} else {
    Write-Host "Исходники уже есть: $src"
}

# --- 4. configure -----------------------------------------------------------
Step 'CMake configure'
$toolchain = Join-Path $vcpkgRoot 'scripts\buildsystems\vcpkg.cmake'
cmake -S $src -B $bld -G 'Visual Studio 17 2022' -A x64 `
    -DCMAKE_TOOLCHAIN_FILE="$toolchain" `
    -DVCPKG_TARGET_TRIPLET=$Triplet `
    -DVCPKG_INSTALLED_DIR="$vcpkgInstalled" `
    -DCMAKE_PREFIX_PATH="$xsdRoot" `
    -DCMAKE_INSTALL_PREFIX="$inst"
if ($LASTEXITCODE -ne 0) { throw 'CMake configure упал' }

if ($ConfigureOnly) { Write-Host 'Готово (configure-only).' -ForegroundColor Green; return }

# --- 5. build ---------------------------------------------------------------
Step 'Сборка bg-cli'
cmake --build $bld --config Release --target bg-cli -- "/m:$Jobs" /verbosity:minimal
if ($LASTEXITCODE -ne 0) { throw 'Сборка упала' }

$exe = Get-ChildItem $bld -Recurse -Filter 'bg-cli.exe' -ErrorAction SilentlyContinue | Select-Object -First 1
if ($exe) { Write-Host "`nГотово: $($exe.FullName)" -ForegroundColor Green } else { Write-Warning 'bg-cli.exe не найден — смотрите лог сборки' }
