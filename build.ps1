$ProjectDirectory = Split-Path -Parent $MyInvocation.MyCommand.Path
$BuildDirectory = Join-Path $ProjectDirectory "build"
$PackageDirectory = Join-Path $BuildDirectory "package"
$VenvPython = Join-Path $ProjectDirectory "venv\Scripts\python.exe"
$Python = if (Test-Path $VenvPython) { $VenvPython } else { "python" }

if (Test-Path $BuildDirectory) {
    Remove-Item -Recurse -Force $BuildDirectory
}

New-Item -ItemType Directory -Path $PackageDirectory -Force | Out-Null
& $Python -m pip install `
    --requirement (Join-Path $ProjectDirectory "requirements.txt") `
    --target $PackageDirectory `
    --platform manylinux2014_x86_64 `
    --implementation cp `
    --python-version 3.13 `
    --only-binary=:all:
if ($LASTEXITCODE -ne 0) {
    throw "Dependency installation failed."
}

Copy-Item (Join-Path $ProjectDirectory "app.py") $PackageDirectory
Compress-Archive -Path (Join-Path $PackageDirectory "*") -DestinationPath (Join-Path $BuildDirectory "lambda.zip") -Force
