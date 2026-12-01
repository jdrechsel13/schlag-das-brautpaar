param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$PassThruArgs
)
$ErrorActionPreference = "Stop"
$script = Join-Path $PSScriptRoot "setup-obs.py"
python $script @PassThruArgs
