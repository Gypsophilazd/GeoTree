Set-Location 'H:\codex\GeoTree\GeoTree-Engineering'
while ($true) {
    $running = Get-CimInstance Win32_Process | Where-Object {
        $_.Name -eq 'python.exe' -and $_.CommandLine -like '*run_deepseek_create30.py*'
    }
    if ($running) {
        Write-Host "A DeepSeek Create-30 batch is already running (PID $($running.ProcessId)). Close this window."
        break
    }
    $secureKey = Read-Host 'Enter DeepSeek API key (hidden, input is not shown)' -AsSecureString
    try {
        $env:DEEPSEEK_API_KEY = [System.Net.NetworkCredential]::new('', $secureKey).Password
        if ([string]::IsNullOrWhiteSpace($env:DEEPSEEK_API_KEY)) { throw 'DeepSeek API key is required' }
        $env:GEOTREE_DEEPSEEK_APPROVED = '1'
        python -u scripts/run_deepseek_create30.py
    } finally {
        Remove-Item Env:DEEPSEEK_API_KEY -ErrorAction SilentlyContinue
        Remove-Item Env:GEOTREE_DEEPSEEK_APPROVED -ErrorAction SilentlyContinue
        $secureKey = $null
    }
    $answer = Read-Host 'Batch exited. Press Enter to enter the key and resume, or type q then Enter to close'
    if ($answer -eq 'q') { break }
}
