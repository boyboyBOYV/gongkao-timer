param(
  [string]$Url,
  [string]$Out,
  [int]$Width = 1440,
  [int]$Height = 1160
)

$edge = 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
$profile = Join-Path $env:TEMP ('edge-shot-' + [guid]::NewGuid().ToString('N').Substring(0, 8))

& $edge --headless=new --disable-gpu --no-first-run --no-default-browser-check `
  --user-data-dir="$profile" --hide-scrollbars `
  --window-size="$Width,$Height" --screenshot="$Out" `
  --virtual-time-budget=3500 $Url 2>$null | Out-Null

for ($i = 0; $i -lt 40; $i++) {
  Start-Sleep -Milliseconds 250
  if (Test-Path -LiteralPath $Out) {
    Start-Sleep -Milliseconds 400
    $len = (Get-Item -LiteralPath $Out).Length
    if ($len -gt 0) {
      Write-Output "ok $Out $len"
      exit 0
    }
  }
}
Write-Output "failed $Out"
exit 1
