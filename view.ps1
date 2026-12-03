# Build the viewer page of an experiment written as text, run on the GPU, and open it.
#   .\view.ps1              asks which experiment (l62, L64, playground...)
#   .\view.ps1 l64 --until 12000
# Arguments after the name go to proto.lif.lang.view (--seed, --until, --only, --all, --out); --cpu runs on Brian2,
# --no-open writes the page without opening it. See src/proto/lif/lang/page.py.
Set-Location $PSScriptRoot
& "$PSScriptRoot\.venv\Scripts\python.exe" -m proto.lif.lang.page @args
exit $LASTEXITCODE
