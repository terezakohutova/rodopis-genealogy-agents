# Opens a new Windows Terminal tab with a fresh Claude Code session that reads a prompt file and does it.
# Used for the long-running streams of rodopis/tab-loop.md: each session writes its successor's prompt
# into genealogy/handoffs/ and opens the successor with this script.
#   powershell -NoProfile -File rodopis/tools/open-tab.ps1 -Name "Tree entry 4" -Prompt genealogy/handoffs/tree-entry-4.md
# On macOS or Linux open a new terminal tab yourself and run:  claude --name "Tree entry 4" "Read the whole prompt in genealogy/handoffs/tree-entry-4.md and do it."
param(
  [Parameter(Mandatory)] [string]$Name,
  [Parameter(Mandatory)] [string]$Prompt,
  [string]$Agent = ''
)
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$abs = if ([IO.Path]::IsPathRooted($Prompt)) { $Prompt } else { Join-Path $root $Prompt }
if (-not (Test-Path $abs)) { "PROMPT FILE MISSING: $abs"; exit 1 }
$n = [regex]::Escape($Name)
$running = Get-CimInstance Win32_Process -Filter "Name='claude.exe'" | Where-Object { $_.CommandLine -match "--name\s+(['`"]?)$n\1(\s|$)" }
if ($running) { "ALREADY RUNNING pid=$($running.ProcessId)"; exit 0 }
$rel = $abs.Replace("$root\", '').Replace('\', '/')
$q = { param($s) $s.Replace("'", "''") }   # single quotes inside the inner PowerShell command
$agentArg = if ($Agent) { "--agent $Agent " } else { '' }
# Clear the variables of the calling session, so the new tab is a clean session of its own.
# Windows Terminal treats ; as its own separator, so every ; in the inner command is written as \;
$clean = "Get-ChildItem Env: | Where-Object { `$_.Name -like 'CLAUDE_CODE_*' -or `$_.Name -in 'CLAUDECODE','CLAUDE_PID' } | ForEach-Object { Remove-Item ('Env:' + `$_.Name) }\; "
$inner = "$clean Set-Location '$(& $q $root)'\; claude $agentArg--name '$(& $q $Name)' 'Read the whole prompt in $(& $q $rel) and do it.'"
wt -w 0 nt --title "$Name" powershell -NoProfile -NoExit -Command $inner
"TAB STARTED: $Name ($rel)"
