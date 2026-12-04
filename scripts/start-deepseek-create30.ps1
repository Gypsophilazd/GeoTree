Set-Location 'H:\codex\GeoTree\GeoTree-Engineering'
$secureKey = Read-Host 'Enter DeepSeek API key (hidden)' -AsSecureString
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
