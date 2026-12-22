if (Get-Command py -ErrorAction SilentlyContinue) {
    py -3 "$PSScriptRoot\setup.py" @args
} else {
    python "$PSScriptRoot\setup.py" @args
}
exit $LASTEXITCODE
