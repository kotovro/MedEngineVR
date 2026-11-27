# Скачивает CodeSynthesis XSD 4.0 (Windows, i686) — генератор C++ из XSD-схем,
# без которого BioGears не собирается из исходников (в vcpkg его нет).
#
#   .\get-xsd.ps1 [-Root <корень репозитория>]
#
# Возвращает путь к каталогу с bin\xsd.exe

[CmdletBinding()]
param(
    [string]$Root = (Split-Path -Parent $PSScriptRoot)
)

$ErrorActionPreference = 'Stop'
$dest = Join-Path $Root '.tools\xsd'
$zip = Join-Path $dest 'xsd.zip'
$url = 'https://www.codesynthesis.com/download/xsd/4.0/windows/i686/xsd-4.0.0-i686-windows.zip'

if (Test-Path (Join-Path $dest 'xsd-4.0.0-i686-windows\bin\xsd.exe')) {
    Write-Host "XSD уже на месте: $dest"
    return (Join-Path $dest 'xsd-4.0.0-i686-windows')
}

New-Item -ItemType Directory -Force -Path $dest | Out-Null

Write-Host "Скачиваю $url"
$ok = $false
try {
    Invoke-WebRequest -Uri $url -OutFile $zip -UseBasicParsing
    $ok = $true
} catch {
    Write-Warning "Invoke-WebRequest не сработал ($($_.Exception.Message)), пробую python"
}

if (-not $ok) {
    $py = (Get-Command python -ErrorAction SilentlyContinue)
    if (-not $py) { throw "Нет ни Invoke-WebRequest, ни python — скачайте XSD вручную: $url" }
    & $py.Source -c "import urllib.request,sys; urllib.request.urlretrieve(sys.argv[1], sys.argv[2])" $url $zip
}

Expand-Archive -Path $zip -DestinationPath $dest -Force
$xsdRoot = Join-Path $dest 'xsd-4.0.0-i686-windows'
if (-not (Test-Path (Join-Path $xsdRoot 'bin\xsd.exe'))) { throw "Распаковка не удалась: $xsdRoot" }

Write-Host "XSD распакован: $xsdRoot"
return $xsdRoot
