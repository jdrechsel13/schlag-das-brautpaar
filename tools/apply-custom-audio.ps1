param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$PassThruArgs
)
$ErrorActionPreference = "Stop"
$script = Join-Path $PSScriptRoot "apply-custom-audio.py"
python $script @PassThruArgs
