$ErrorActionPreference='Stop'
$data=Join-Path $env:LOCALAPPDATA 'LingDesktop'
New-Item -Type Directory -Force $data | Out-Null
$desktop=[Environment]::GetFolderPath('Desktop')
$startup=[Environment]::GetFolderPath('Startup')
$old=Join-Path $desktop '凌-Codex连接助手.lnk'
$backup=Join-Path $data '原连接助手.lnk'
if ((Test-Path $old) -and !(Test-Path $backup)) {Copy-Item -LiteralPath $old -Destination $backup}
$shell=New-Object -ComObject WScript.Shell
$link=$shell.CreateShortcut($old)
$link.TargetPath=(Get-Command pythonw.exe).Source
$link.Arguments='"'+(Join-Path $PSScriptRoot 'ling.pyw')+'"'
$link.WorkingDirectory=$PSScriptRoot
$link.IconLocation="$data\ling.ico,0"
$link.Description='凌 · 桌面伴侣'
$link.Save()
Copy-Item -LiteralPath $old -Destination "$data\Ling.lnk" -Force
Copy-Item -LiteralPath $old -Destination "$startup\Ling.lnk" -Force
$shell.CreateShortcut($old) | Format-List TargetPath,Arguments,WorkingDirectory
