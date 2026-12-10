$ErrorActionPreference = 'Stop'
$repoUrl = 'https://github.com/shashankkumar8/Pramaan.git'
$sourceRoot = (Get-Location).Path
$tempRepo = Join-Path $env:TEMP ("pramaan-publish-" + [guid]::NewGuid().ToString('N'))

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw 'Git is not installed. Install Git for Windows and rerun this script.'
}

Write-Host 'Cloning the existing Pramaan repository...' -ForegroundColor Cyan
git clone --branch main $repoUrl $tempRepo
if ($LASTEXITCODE -ne 0) { throw 'Could not clone the GitHub repository. Check connectivity and GitHub authentication.' }

try {
    Write-Host 'Copying the complete source tree while keeping the remote Git history...' -ForegroundColor Cyan
    $excluded = @('.git', 'node_modules', '.venv', '__pycache__', '.pytest_cache', 'dist', 'static', '.sessions')
    Get-ChildItem -LiteralPath $sourceRoot -Force | Where-Object {
        $_.Name -notin $excluded -and $_.Name -notmatch '^\.env($|\.)' -and $_.Name -notmatch '\.(db|sqlite|sqlite3)$'
    } | ForEach-Object {
        Copy-Item -LiteralPath $_.FullName -Destination $tempRepo -Recurse -Force
    }

    git -C $tempRepo add -A
    if ($LASTEXITCODE -ne 0) { throw 'Git could not stage the source tree.' }

    git -C $tempRepo diff --cached --quiet
    if ($LASTEXITCODE -eq 1) {
        git -C $tempRepo commit -m 'Publish Pramaan evidence research workbench'
        if ($LASTEXITCODE -ne 0) { throw 'Commit failed. Configure your Git author name/email and retry.' }
    } elseif ($LASTEXITCODE -ne 0) {
        throw 'Could not inspect staged changes.'
    } else {
        Write-Host 'The GitHub repository already matches this source tree.' -ForegroundColor Yellow
    }

    git -C $tempRepo push origin main
    if ($LASTEXITCODE -ne 0) { throw 'Push failed. Check GitHub authentication and repository write permission.' }

    Write-Host 'Published successfully:' $repoUrl -ForegroundColor Green
}
finally {
    if (Test-Path $tempRepo) { Remove-Item -LiteralPath $tempRepo -Recurse -Force -ErrorAction SilentlyContinue }
}
