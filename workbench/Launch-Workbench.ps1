$ErrorActionPreference = 'Stop'
$node = (Get-Command node.exe -ErrorAction Stop).Source
Set-Location -LiteralPath $PSScriptRoot
& $node (Join-Path $PSScriptRoot 'serve.mjs')
