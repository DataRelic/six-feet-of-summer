#Requires -Version 5.1
<# Run one monitored Blender worker. Create scratch/pause to stop between frames. #>
[CmdletBinding()]
param(
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string] $Reel = 'proof',
    [ValidatePattern('^[a-z0-9-]+$')][string] $Shot,
    [int] $First = 1,
    [int] $Last = 4320,
    [int[]] $Frames,
    [ValidateRange(220,16384)][int] $Width = 1320,
    [ValidateRange(1,4096)][int] $Samples = 32,
    [ValidateSet('OPTIX','CUDA','HIP','ONEAPI','CPU')][string] $Device = 'OPTIX',
    [string] $Blender = $env:BLENDER,
    [switch] $Save,
    [switch] $Build,
    [switch] $FromShots,
    [switch] $ShareCpu
)
$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$Work = Join-Path $Root 'scratch'
$null = New-Item -ItemType Directory -Force -Path $Work
if (!$Blender) {
    $Found = Get-Command blender.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($Found) { $Blender = $Found.Source }
    else { $Blender = Join-Path $env:ProgramFiles 'Blender Foundation\Blender 5.2\blender.exe' }
}
if (!(Test-Path -LiteralPath $Blender -PathType Leaf)) { throw 'Set BLENDER to the Blender 5.2 executable.' }
if (Test-Path -LiteralPath (Join-Path $Work 'pause')) { throw 'Paused by scratch/pause.' }
function Get-RenderContenders([int] $Owner = 0) {
    $Others = @(Get-Process -Name blender,ffmpeg,HandBrakeCLI -ErrorAction SilentlyContinue |
        Where-Object { $_.Id -ne $Owner })
    if (!$ShareCpu -or $Device -eq 'CPU' -or $Others.Count -ne 1 -or $Others[0].Name -ne 'blender') {
        return $Others
    }
    # Opt-in sharing with one explicitly CPU-only, thread-limited Blender job.
    # An unspecified device, an unknown command or an extra renderer yields the card.
    $Line = (Get-CimInstance Win32_Process -Filter "ProcessId=$($Others[0].Id)").CommandLine
    if ($Line -and $Line -match '\s--device(?:\s+|=)CPU(?=\s|$)' -and
            [regex]::Matches($Line, '\s--device(?:\s|=)').Count -eq 1 -and
            $Line -notmatch '\s--cycles-device' -and
            $Line -match '\s(?:-t|--threads)\s+([1-9]\d*)(?=\s|$)' -and
            [int]$Matches[1] -le [Math]::Floor([Environment]::ProcessorCount / 4)) {
        return
    }
    return $Others
}
if (Get-RenderContenders) { throw 'Another worker is active. Check its job before proceeding.' }
$Drive = (Get-Item -LiteralPath $Work).PSDrive.Name
$Nvidia = Get-Command nvidia-smi.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
function Read-RenderHeadroom {
    $Free = (Get-PSDrive -Name $Drive).Free / 1GB
    $Ram = (Get-CimInstance -ClassName Win32_OperatingSystem).FreePhysicalMemory / 1MB
    $Gpu = @($null,$null,$null,$null)
    if ($Nvidia) {
        $Raw = & $Nvidia.Source '--query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu' '--format=csv,noheader,nounits' | Select-Object -First 1
        if ($Raw -match '^(\d+),\s*(\d+),\s*(\d+),\s*(\d+)$') {
            $Gpu = @([int]$Matches[1],[int]$Matches[2],[int]$Matches[3],[int]$Matches[4])
        }
    }
    [pscustomobject]@{
        utc = [DateTime]::UtcNow.ToString('o')
        diskFreeGiB = [Math]::Round($Free, 2)
        ramFreeGiB = [Math]::Round($Ram, 2)
        gpuPercent = $Gpu[0]
        vramMiB = $Gpu[1]
        totalMiB = $Gpu[2]
        celsius = $Gpu[3]
    }
}
function Test-Pressure($Sample) {
    return ($Sample.diskFreeGiB -lt 18 -or $Sample.ramFreeGiB -lt 10 -or
        ($Sample.totalMiB -and ($Sample.totalMiB - $Sample.vramMiB -lt 2048)) -or
        $Sample.celsius -ge 81)
}
$Initial = Read-RenderHeadroom
$Initial | Format-Table
if ((Test-Pressure $Initial) -or $Initial.gpuPercent -ge 82) { throw 'Check available headroom before starting.' }
$Name = "$Reel-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
$Output = Join-Path $Work "$Name.log"
$Errors = Join-Path $Work "$Name.err"
$Metrics = Join-Path $Work "$Name.csv"
$Signal = "scratch/$Name.stop"
$Hold = Join-Path $Work "$Name.hold"
$HeldSince = $null
$ClearProbes = 0
$Arguments = @('-b','--factory-startup','-t','12','--disable-autoexec','--python-exit-code','1','-P','film/photograph.py',
               '--','--device',$Device,'--reel',$Reel,'--first',$First,'--last',$Last,
               '--width',$Width,'--samples',$Samples,'--signal',$Signal)
if ($Shot) { $Arguments += @('--shot',$Shot) }
if ($Frames) { $Arguments += @('--frames') + $Frames }
if ($Build) { $Arguments += '--build' }
if ($Save) { $Arguments += '--save' }
if ($FromShots) { $Arguments += '--from-shots' }
$Worker = Start-Process -FilePath $Blender -WorkingDirectory $Root -WindowStyle Hidden -ArgumentList $Arguments -PassThru -RedirectStandardOutput $Output -RedirectStandardError $Errors
Write-Output "Blender running. See scratch/$Name.log"
$LastUpdate = ''
try {
    while (!$Worker.WaitForExit(2300)) {
        $Now = Read-RenderHeadroom
        $Worker.Refresh()
        $Now | Add-Member -NotePropertyName peakRamMiB -NotePropertyValue ([Math]::Round($Worker.PeakWorkingSet64/1MB))
        $Now | Export-Csv -NoTypeInformation -Append -Path $Metrics
        $EndLine = Get-Content -LiteralPath $Output -Tail 1
        if ($EndLine -and $EndLine -ne $LastUpdate) {
            Write-Output $EndLine
            $LastUpdate = $EndLine
        }
        $Other = @(Get-RenderContenders $Worker.Id)
        if ((Test-Pressure $Now) -or ($HeldSince -and ([DateTime]::UtcNow-$HeldSince).TotalSeconds -ge 42)) {
            $Why = if ($HeldSince) { 'Releasing the device after a hold' } else { 'Resource pressure' }
            Write-Output $Why
            Set-Content -LiteralPath (Join-Path $Root $Signal) -Value $Why
        } elseif ($Other.Count) {
            $ClearProbes = 0
            if (!$HeldSince) {
                $HeldSince = [DateTime]::UtcNow
                $Why = 'Other workers ' + ($Other.Name -join ', ')
                Write-Output $Why
                Set-Content -LiteralPath $Hold -Value $Why
            }
        } elseif ($HeldSince) {
            # Keep the scene resident for a short interruption. Recheck both
            # competing processes and the actual device before clearing the hold.
            if ($Now.gpuPercent -lt 74) { $ClearProbes++ } else { $ClearProbes = 0 }
            if ($ClearProbes -ge 2) {
                Remove-Item -LiteralPath $Hold
                $HeldSince = $null
                Write-Output 'Headroom restored'
            }
        }
    }
    $Worker.WaitForExit()
    Get-Content -LiteralPath $Output -Tail 5
    if ($Worker.ExitCode -ne 0) {
        Get-Content -LiteralPath $Errors -Tail 15
        throw "Blender exited with code $($Worker.ExitCode)"
    }
    if (!(Select-String -Path $Output -Pattern '^COMPLETE$' -Quiet)) {
        throw 'Stopped at a frame boundary. Check headroom, then resume with the same command.'
    }
} finally {
    if (!$Worker.HasExited) { Set-Content -LiteralPath (Join-Path $Root $Signal) -Value 'Monitor interrupted' }
}
