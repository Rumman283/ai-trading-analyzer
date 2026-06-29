$Output = "monitor_results.txt"
"--- Performance Monitoring Log (5 Minutes) ---" | Out-File $Output
$StartTime = Get-Date

for ($i = 0; $i -lt 30; $i++) {
    $Now = Get-Date
    "Time: $($Now.ToShortTimeString())" | Out-File -Append $Output
    
    $electron = Get-Process -Name electron -ErrorAction SilentlyContinue
    $python = Get-Process -Name python -ErrorAction SilentlyContinue
    $node = Get-Process -Name node -ErrorAction SilentlyContinue

    if ($electron) {
        $elecCPU = ($electron | Measure-Object -Property CPU -Sum).Sum
        $elecMem = ($electron | Measure-Object -Property WorkingSet64 -Sum).Sum / 1MB
        "Electron - CPU: $([math]::Round($elecCPU, 2))s, Mem: $([math]::Round($elecMem, 2)) MB" | Out-File -Append $Output
    }
    if ($python) {
        $pyCPU = ($python | Measure-Object -Property CPU -Sum).Sum
        $pyMem = ($python | Measure-Object -Property WorkingSet64 -Sum).Sum / 1MB
        "Python - CPU: $([math]::Round($pyCPU, 2))s, Mem: $([math]::Round($pyMem, 2)) MB" | Out-File -Append $Output
    }
    if ($node) {
        $nodeCPU = ($node | Measure-Object -Property CPU -Sum).Sum
        $nodeMem = ($node | Measure-Object -Property WorkingSet64 -Sum).Sum / 1MB
        "Node - CPU: $([math]::Round($nodeCPU, 2))s, Mem: $([math]::Round($nodeMem, 2)) MB" | Out-File -Append $Output
    }
    "------------------------" | Out-File -Append $Output
    Start-Sleep -Seconds 10
}
"Monitoring Complete." | Out-File -Append $Output
