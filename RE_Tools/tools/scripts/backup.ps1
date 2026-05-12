$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$backupDir = "E:\games\Horsey Game\RE_Tools\backup_$timestamp"
New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
Copy-Item "E:\games\Horsey Game\RE_Tools\sdk\hook_dll\main_hook.cpp" $backupDir
Copy-Item "E:\games\Horsey Game\RE_Tools\sdk\injector\injector.cpp" $backupDir
Copy-Item "E:\games\Horsey Game\RE_Tools\docs\ReverseEngineeringProgress.md" $backupDir
Write-Host "Backup saved to: $backupDir"
Get-ChildItem $backupDir