param([string]$GameDir = (Split-Path -Parent $PSScriptRoot))
$ErrorActionPreference = 'Stop'
function Get-FileHash {
 param([string]$LiteralPath,[string]$Algorithm)
 $stream=[System.IO.File]::OpenRead($LiteralPath)
 try { $sha=[System.Security.Cryptography.SHA256]::Create(); try { $bytes=$sha.ComputeHash($stream) } finally { $sha.Dispose() } }
 finally { $stream.Dispose() }
 [pscustomobject]@{Hash=([BitConverter]::ToString($bytes).Replace('-', ''))}
}

try {
 $game = [IO.Path]::GetFullPath((Resolve-Path -LiteralPath $GameDir).Path)
 $markerDir = Join-Path $game 'ViceChinesePatch'
 $manifest = Join-Path $markerDir 'installed.json'
 if (-not (Test-Path -LiteralPath (Join-Path $game 'Vice Signalling.exe'))) { throw '请将补丁文件夹放回游戏目录后运行卸载。' }
 if (-not (Test-Path -LiteralPath $manifest)) { throw '未找到此补丁的安装记录。' }
 $running = Get-Process -Name 'Vice Signalling' -ErrorAction SilentlyContinue | Where-Object { try { [string]::Equals($_.Path, (Join-Path $game 'Vice Signalling.exe'), [StringComparison]::OrdinalIgnoreCase) } catch { $false } }
 if ($running) { throw '请先关闭游戏，再运行卸载。' }
 $items = Get-Content -LiteralPath $manifest -Raw -Encoding UTF8 | ConvertFrom-Json
 $tracked = New-Object 'System.Collections.Generic.HashSet[string]' ([StringComparer]::OrdinalIgnoreCase)
 foreach ($entry in $items) { [void]$tracked.Add(([string]$entry.Path).Replace('/', '\')) }
 $otherPlugins = $false
 foreach ($folder in @('BepInEx\plugins','BepInEx\patchers')) {
  $pluginDir = Join-Path $game $folder
  if (Test-Path -LiteralPath $pluginDir) {
   foreach ($dll in @(Get-ChildItem -LiteralPath $pluginDir -Filter '*.dll' -File -Recurse)) {
    $relative = $dll.FullName.Substring($game.Length).TrimStart('\')
    if (-not $tracked.Contains($relative)) { $otherPlugins = $true }
   }
  }
 }
 if ($otherPlugins) { Write-Host '检测到其他插件，卸载时将保留共享加载器及翻译器依赖。' }
 $remaining = New-Object System.Collections.ArrayList
 foreach ($item in $items) {
  $dest = [IO.Path]::GetFullPath((Join-Path $game $item.Path))
  $prefix = $game.TrimEnd('\') + '\'
  if (-not $dest.StartsWith($prefix,[StringComparison]::OrdinalIgnoreCase)) { throw '安装记录中存在无效路径，已停止卸载。' }
  $relative = ([string]$item.Path).Replace('/', '\')
  $shared = $relative -match '^(BepInEx\\core\\|BepInEx\\plugins\\XUnity|BepInEx\\config\\AutoTranslatorConfig\.ini$|winhttp\.dll$|doorstop_config\.ini$|\.doorstop_version$)'
  if ($otherPlugins -and $shared -and (Test-Path -LiteralPath $dest)) { [void]$remaining.Add($item); continue }
  if (Test-Path -LiteralPath $dest) {
   if ((Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash -eq $item.Hash) { Remove-Item -LiteralPath $dest -Force }
   else { Write-Host "保留已修改文件：$($item.Path)"; [void]$remaining.Add($item) }
  }
 }
 if ($remaining.Count -eq 0) { Remove-Item -LiteralPath $manifest -Force; if (-not (Get-ChildItem -LiteralPath $markerDir -Force)) { Remove-Item -LiteralPath $markerDir -Force }; Write-Host '补丁文件已卸载。' }
 else { ConvertTo-Json -InputObject @($remaining.ToArray()) -Depth 4 | Set-Content -LiteralPath $manifest -Encoding UTF8; Write-Host '共享或已修改文件及安装记录已保留，请手动核查。' }
 Write-Host '若曾在 Steam 设置 -force-d3d11，可按需从 Steam 启动选项中移除。'
} catch { Write-Host "卸载未完成：$($_.Exception.Message)" -ForegroundColor Red; exit 1 }
