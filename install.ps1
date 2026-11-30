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
 $payload = Join-Path $PSScriptRoot 'payload'
 if (-not (Test-Path -LiteralPath (Join-Path $game 'Vice Signalling.exe'))) { throw '请先将解压出的补丁文件夹放到 Vice Signalling.exe 所在目录，再运行安装。' }
 $running = Get-Process -Name 'Vice Signalling' -ErrorAction SilentlyContinue | Where-Object { try { [string]::Equals($_.Path, (Join-Path $game 'Vice Signalling.exe'), [StringComparison]::OrdinalIgnoreCase) } catch { $false } }
 if ($running) { throw '请先关闭游戏，再运行安装。' }
 $assembly = Join-Path $game 'Vice Signalling_Data\Managed\Assembly-CSharp.dll'
 if (-not (Test-Path -LiteralPath $assembly)) { throw '未找到游戏程序集，请检查游戏目录。' }
 $expected = '6A5158AAA2E06E4F7E9F133BFEC91F7AB3FCFCD7387736D2AC877FCC203B1B65'
 if ((Get-FileHash -LiteralPath $assembly -Algorithm SHA256).Hash -ne $expected) { throw '游戏版本与此补丁的测试版本不同，安装已停止。' }
 $markerDir = Join-Path $game 'ViceChinesePatch'
 $manifest = Join-Path $markerDir 'installed.json'
 if (Test-Path -LiteralPath $manifest) { throw '检测到此补丁的安装记录，请先运行卸载工具。' }
 $files = @(Get-ChildItem -LiteralPath $payload -File -Recurse)
 $copy = New-Object System.Collections.ArrayList
 foreach ($f in $files) {
  $relative = $f.FullName.Substring($payload.Length).TrimStart('\','/')
  $dest = Join-Path $game $relative
  if (Test-Path -LiteralPath $dest) {
   if (-not (Test-Path -LiteralPath $dest -PathType Leaf)) { throw "目标路径被占用：$relative" }
   if ((Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash -ne (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash) { throw "检测到不同的已有文件：$relative。为保护已有插件，安装已停止。" }
  } else { [void]$copy.Add([pscustomobject]@{Source=$f.FullName; Relative=$relative; Hash=(Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash}) }
 }
 New-Item -ItemType Directory -Force -Path $markerDir | Out-Null
 $installed = New-Object System.Collections.ArrayList
 function Save-Manifest { ConvertTo-Json -InputObject @($installed.ToArray()) -Depth 4 | Set-Content -LiteralPath $manifest -Encoding UTF8 }
 Save-Manifest
 foreach ($item in $copy) {
  $dest = Join-Path $game $item.Relative
  New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dest) | Out-Null
  [void]$installed.Add([pscustomobject]@{Path=$item.Relative; Hash=$item.Hash})
  Save-Manifest
  Copy-Item -LiteralPath $item.Source -Destination $dest
 }
 Write-Host "安装完成。游戏目录：$game"
 Write-Host '通过 Steam 游戏属性设置启动参数 -force-d3d11，或使用游戏目录中的 Start Vice Signalling DX11.cmd。'
} catch { Write-Host "安装未完成：$($_.Exception.Message)" -ForegroundColor Red; if ($manifest -and (Test-Path -LiteralPath $manifest)) { Write-Host '已产生安装记录，可运行卸载工具清理已安装的文件。' }; exit 1 }
