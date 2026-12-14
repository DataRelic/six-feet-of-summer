#Requires -Version 5.1
<# Check by default. Render is an explicit, resumable UHD print from the saved cameras. #>
[CmdletBinding()]
param(
    [ValidateSet('Check','Test','Render')][string] $Mode = 'Check',
    [ValidateSet('OPTIX','CUDA','HIP','ONEAPI','CPU')][string] $Device = 'OPTIX',
    [string] $Blender = $env:BLENDER
)
$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Push-Location -LiteralPath $Root
try {
    if (!$Blender) {
        $Blender = (Get-Command blender.exe -CommandType Application -ErrorAction SilentlyContinue |
            Select-Object -First 1).Source
        if (!$Blender) { $Blender = Join-Path $env:ProgramFiles 'Blender Foundation\Blender 5.2\blender.exe' }
    }
    if (!(Test-Path -LiteralPath $Blender -PathType Leaf)) { throw 'Set BLENDER to the Blender 5.2 executable.' }
    foreach ($Tool in 'python','ffmpeg','ffprobe') { $null = Get-Command $Tool -CommandType Application }
    & python -c "import cairo, PIL, numpy, soundfile; import sys; sys.path.insert(0,'film'); import music; music.verify_audio()"
    if ($LASTEXITCODE) { throw 'Check the Python packages and the performance file.' }
    if (!(Test-Path -LiteralPath 'local-media/summer.wav')) { throw 'Restore sound with python tools/sound.py' }
    Write-Output 'Checking the 31 originals. This does not photograph any frames.'
    & $Blender -b --factory-startup -t 4 --disable-autoexec --python-exit-code 1 -P tools/inspect_shots.py -- --check-uhd
    if ($LASTEXITCODE) { throw 'Check the saved Blender originals.' }
    if ($Mode -eq 'Check') { return }
    $Job = @{
        Reel = 'uhd'
        FromShots = $true
        Width = 3840
        Samples = 96
        Device = $Device
        Blender = $Blender
    }
    if ($Mode -eq 'Test') {
        & .\tools\Photograph.ps1 @Job -Frames 2626,2627,2628,3931,4133
        return
    }
    & .\tools\Photograph.ps1 @Job -First 1 -Last 4320
    & python tools/lettering.py --width 3840
    if ($LASTEXITCODE) { throw 'UHD title exposure failed.' }
    & python tools/assemble.py uhd --output SixFeetOfSummer-4K --uhd --crf 14
    if ($LASTEXITCODE) { throw 'UHD conform failed.' }
    & python tools/review.py exports/SixFeetOfSummer-4K.mp4
    if ($LASTEXITCODE) { throw 'Check the UHD print.' }
} finally {
    Pop-Location
}
