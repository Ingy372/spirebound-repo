# Puts the Arbiter's AI key into server\local.env (a file on this PC only, never sent to GitHub).
# The key is typed or pasted hidden here; it is never shown, and never goes in a chat.
#   powershell -File windows\Set-AI-Key.ps1          ask for the key and save it
#   powershell -File windows\Set-AI-Key.ps1 -Show    say whether a key is saved (never shows the key)
param([switch]$Show)
$envFile = Join-Path (Split-Path $PSScriptRoot -Parent) "server\local.env"
$lines = @(); if (Test-Path $envFile) { $lines = @(Get-Content $envFile) }
if ($Show) {
  $has = $lines | Where-Object { $_ -match '^\s*SPIRE_AI_KEY=\S' -and $_ -notmatch 'paste' }
  if ($has) { Write-Host "An AI key is saved in server\local.env." } else { Write-Host "No AI key is saved yet." }
  exit 0
}
Write-Host "Paste the key from console.anthropic.com (it starts with sk-ant-) and press Enter."
Write-Host "Nothing will show while you paste; that is on purpose."
$sec = Read-Host -AsSecureString "Key"
$key = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec)).Trim()
if ($key -notmatch '^sk-ant-[A-Za-z0-9_\-]{20,}$') { Write-Host "That does not look like an Anthropic key (it should start with sk-ant-). Nothing was saved."; Read-Host "Press Enter to close"; exit 1 }
$lines = @($lines | Where-Object { $_ -notmatch '^\s*SPIRE_AI_KEY=' }) + "SPIRE_AI_KEY=$key"
[IO.File]::WriteAllLines($envFile, $lines, (New-Object Text.UTF8Encoding $false))
Write-Host "Saved. Tell Claude the key is in, and it will do the rest."
Read-Host "Press Enter to close"
