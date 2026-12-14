#Requires -Version 5.1
<#
.SYNOPSIS
    Read-only Windows observations before a render. This starts no renderers.
.PARAMETER WorkDirectory
    An existing local directory on the intended output or cache drive.
    Defaults to the checkout. Run again for each separate working drive.
#>
[CmdletBinding()]
param([string] $WorkDirectory = (Split-Path -Parent $PSScriptRoot))

if ($env:OS -ne 'Windows_NT') {
    throw 'Run this check on the Windows workstation that will render the film.'
}

Write-Output 'Workstation snapshot. Missing readings mean unknown, never idle.'
Write-Output ("Logical processors visible to this shell: {0}" -f [Environment]::ProcessorCount)

foreach ($tool in 'blender.exe', 'ffmpeg.exe', 'ffprobe.exe', 'git.exe') {
    $app = Get-Command -Name $tool -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1
    if ($app) {
        Write-Output ("{0} found on PATH" -f $tool)
    } else {
        Write-Output ("{0} not on PATH. Check the installation separately." -f $tool)
    }
}

try {
    $folder = Get-Item -LiteralPath $WorkDirectory -ErrorAction Stop
    if (-not $folder.PSIsContainer -or $folder.PSProvider.Name -ne 'FileSystem') {
        throw 'Expected a directory.'
    }
    $drive = Get-PSDrive -Name $folder.PSDrive.Name -PSProvider FileSystem -ErrorAction Stop
    if ($null -eq $drive.Free) { throw 'No free space reading.' }
    Write-Output ("Selected drive {0}: {1:N1} GiB free" -f $drive.Name, ($drive.Free / 1GB))
} catch {
    Write-Warning 'Free space unknown. Verify the actual destination in File Explorer.'
}

try {
    $jobs = @(Get-Process -ErrorAction Stop | Where-Object {
        $_.ProcessName -in 'blender', 'blender-launcher', 'ffmpeg', 'HandBrakeCLI'
    })
    if ($jobs.Count) {
        Write-Warning 'Existing Blender or media processes. Check their work before scheduling anything.'
        foreach ($job in $jobs) {
            Write-Output ("{0} PID {1}, working set {2:N1} GiB" -f $job.ProcessName, $job.Id, ($job.WorkingSet64 / 1GB))
        }
    } else {
        Write-Output 'No matching Blender or encoder processes observed. Check other workloads too.'
    }
} catch {
    Write-Warning 'Process list unknown. Inspect Task Manager.'
}

try {
    $cards = @(Get-CimInstance -ClassName Win32_VideoController -ErrorAction Stop)
    if (-not $cards.Count) { throw 'No adapters returned.' }
    foreach ($card in $cards) {
        if (-not $card.Name) { throw 'No adapter name.' }
        Write-Output ("Display adapter: {0}, driver {1}" -f $card.Name, $card.DriverVersion)
    }
} catch {
    Write-Warning 'Adapter list unknown. Verify devices in Windows and Blender.'
}

$smi = Get-Command -Name 'nvidia-smi.exe' -CommandType Application -ErrorAction SilentlyContinue |
    Select-Object -First 1
if (-not $smi) {
    Write-Warning 'No nvidia-smi on PATH. Check GPU compute usage and dedicated memory in Task Manager or vendor tools.'
}

foreach ($sample in 1..3) {
    if ($sample -gt 1) { Start-Sleep -Seconds 1 }
    Write-Output ("Sample {0}/3" -f $sample)
    try {
        $cpus = @(Get-CimInstance -ClassName Win32_Processor -ErrorAction Stop)
        if (-not $cpus.Count) { throw 'No processor data.' }
        foreach ($cpu in $cpus) {
            if ($null -eq $cpu.LoadPercentage) { throw 'No load reading.' }
            Write-Output ("CPU load: {0}%" -f $cpu.LoadPercentage)
        }
    } catch {
        Write-Warning 'CPU load unknown. Inspect Task Manager.'
    }
    try {
        $os = Get-CimInstance -ClassName Win32_OperatingSystem -ErrorAction Stop
        if ($null -eq $os.FreePhysicalMemory -or -not $os.TotalVisibleMemorySize) {
            throw 'No memory reading.'
        }
        # WMI reports KiB. There are 1,048,576 KiB in one GiB.
        Write-Output ("RAM free: {0:N1} of {1:N1} GiB" -f ($os.FreePhysicalMemory / 1MB), ($os.TotalVisibleMemorySize / 1MB))
    } catch {
        Write-Warning 'RAM headroom unknown. Inspect Task Manager.'
    }
    if ($smi) {
        try {
            $gpu = & $smi.Source '--query-gpu=index,name,utilization.gpu,memory.used,memory.total,temperature.gpu' '--format=csv' 2>$null
            if ($LASTEXITCODE -ne 0 -or @($gpu).Count -lt 2) { throw 'GPU query failed.' }
            Write-Output $gpu
            if ($gpu -match 'N/A|Not Supported') {
                Write-Warning 'Some GPU readings are unavailable. Check them with vendor tools.'
            }
        } catch {
            Write-Warning 'NVIDIA query failed. Check utilization, VRAM and temperature separately.'
            $smi = $null
        }
    }
}

Write-Output 'Review competing work, peak usage and available space before starting a single test job.'
