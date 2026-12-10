param([Parameter(Mandatory=$true)][string]$BaseUrl, [int]$Seconds=90)
$ok=0; $failed=0; $end=(Get-Date).AddSeconds($Seconds)
while ((Get-Date) -lt $end) {
    try {
        $r=Invoke-RestMethod ($BaseUrl.TrimEnd('/')+'/health') -TimeoutSec 3 -ErrorAction Stop
        if ($r.status -ne 'healthy') { throw 'Not healthy' }
        $ok++
        Write-Host "$(Get-Date -Format HH:mm:ss) OK $($r.version)"
    } catch {
        $failed++
        Write-Host "$(Get-Date -Format HH:mm:ss) FAILED $_"
    }
    Start-Sleep -Milliseconds 500
}
Write-Host "Successful: $ok; Failed: $failed"
