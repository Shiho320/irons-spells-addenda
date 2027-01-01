# 从整合包实例复制编译期依赖 jar 到 libs/
# 用法：
#   powershell -ExecutionPolicy Bypass -File .\setup-libs.ps1 -ModsDir 'D:\某个实例\mods'
param(
    [string]$ModsDir = ''
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$libs = Join-Path $root 'libs'
New-Item -ItemType Directory -Force -Path $libs | Out-Null

if (-not $ModsDir) {
    throw "请用 -ModsDir 指定整合包实例的 mods 目录，例如：-ModsDir 'D:\某个实例\mods'"
}
if (-not (Test-Path -LiteralPath $ModsDir)) {
    throw "找不到 mods 目录：$ModsDir（用 -ModsDir 指定实例的 mods 目录）"
}

$wanted = @{
    'irons_spellbooks'          = 'irons_spellbooks-*.jar'
    'irons_lib'                 = 'irons_lib-*.jar'
    'skillcasting'              = 'skillcasting-*.jar'
    'curios'                    = 'curios-neoforge-*.jar'
    'geckolib'                  = 'geckolib-neoforge-*.jar'
    'playeranimator'            = 'player-animation-lib-*.jar'
    'jei'                       = 'jei-1.21.1-neoforge-*.jar'
}

foreach ($name in $wanted.Keys) {
    $pattern = $wanted[$name]
    $found = Get-ChildItem -LiteralPath $ModsDir -Filter $pattern -File -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -notlike '*sources*' -and $_.Name -notlike '*.disabled' } |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1
    if ($found) {
        Copy-Item -LiteralPath $found.FullName -Destination (Join-Path $libs $found.Name) -Force
        Write-Host "[ok]   $($found.Name)"
    } else {
        Write-Warning "[miss] $name ($pattern) —— 请确认该实例里安装了对应模组"
    }
}

Write-Host ""
Get-ChildItem -LiteralPath $libs -Filter '*.jar' | Select-Object Name, Length
