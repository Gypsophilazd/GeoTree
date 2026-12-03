# Start Studio with DeepSeek credentials scoped to the WSL child.
$oldKey = $env:DEEPSEEK_API_KEY
$key = $oldKey
if ([string]::IsNullOrWhiteSpace($key)) { $key = Read-Host 'DeepSeek API key' -MaskInput }
if ([string]::IsNullOrWhiteSpace($key)) { throw 'DeepSeek API key is required' }
$oldEnv = $env:WSLENV
try {
    $env:DEEPSEEK_API_KEY = $key
    $env:WSLENV = ("$oldEnv" + ':DEEPSEEK_API_KEY/u').TrimStart(':')
    wsl -d Ubuntu --cd /mnt/h/codex/GeoTree/GeoTree-Engineering -- env GEOTREE_DEEPSEEK_APPROVED=1 PYTHONPATH=src ../GeoTree-latest/.venv/bin/python -m uvicorn studio.backend.app:app --host 127.0.0.1 --port 18962
} finally {
    $env:DEEPSEEK_API_KEY = $oldKey
    $env:WSLENV = $oldEnv
    $key = $null
}
