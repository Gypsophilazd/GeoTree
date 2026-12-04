Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

$root = 'H:\codex\GeoTree\GeoTree-Engineering'
Set-Location $root
$runDir = Join-Path $root '.geotree\deepseek-create30'
$logPath = Join-Path $runDir 'key-prompt.log'
$batchLog = Join-Path $runDir 'batch-console.log'
$workers = '4'

function Write-Log([string]$message) {
    $line = '{0} {1}' -f (Get-Date -Format 'yyyy-MM-ddTHH:mm:ss.fffzzz'), $message
    Add-Content -LiteralPath $logPath -Value $line -Encoding UTF8
}

Write-Log "prompt script start pid=$PID workers=$workers"

$running = Get-CimInstance Win32_Process | Where-Object {
    $_.Name -eq 'python.exe' -and $_.CommandLine -like '*run_deepseek_create30*'
}
if ($running) {
    Write-Log "batch already running pid=$($running.ProcessId); exiting"
    [System.Windows.Forms.MessageBox]::Show(
        "A DeepSeek Create-30 batch is already running (PID $($running.ProcessId)).",
        'GeoTree DeepSeek') | Out-Null
    exit 0
}

$lastKey = $null
while ($true) {
    $key = $null
    if ($lastKey) {
        $reuse = [System.Windows.Forms.MessageBox]::Show(
            "批量已退出。使用上次输入的密钥继续？`n`n是 = 复用密钥并继续`n否 = 重新输入密钥`n取消 = 结束",
            'GeoTree DeepSeek',
            [System.Windows.Forms.MessageBoxButtons]::YesNoCancel,
            [System.Windows.Forms.MessageBoxIcon]::Question)
        if ($reuse -eq [System.Windows.Forms.DialogResult]::Yes) {
            $key = $lastKey
            Write-Log 'reusing previous key'
        } elseif ($reuse -eq [System.Windows.Forms.DialogResult]::Cancel) {
            Write-Log 'user cancelled reuse dialog'
            break
        }
    }

    if (-not $key) {
        $form = New-Object System.Windows.Forms.Form
        $form.Text = 'GeoTree · DeepSeek API Key'
        $form.Size = New-Object System.Drawing.Size(520, 190)
        $form.StartPosition = 'CenterScreen'
        $form.TopMost = $true
        $form.FormBorderStyle = 'FixedDialog'
        $form.MaximizeBox = $false
        $form.MinimizeBox = $false

        $label = New-Object System.Windows.Forms.Label
        $label.Text = "DeepSeek Create-30 需要 API Key（仅保存在本进程环境，不进入聊天）。`n输入后点击[确定]开始/继续评测；点[取消]关闭。"
        $label.Location = New-Object System.Drawing.Point(16, 14)
        $label.Size = New-Object System.Drawing.Size(480, 50)
        $form.Controls.Add($label)

        $box = New-Object System.Windows.Forms.TextBox
        $box.Name = 'key'
        $box.UseSystemPasswordChar = $true
        $box.Location = New-Object System.Drawing.Point(16, 72)
        $box.Size = New-Object System.Drawing.Size(472, 24)
        $box.Anchor = 'Left,Right,Top'
        $form.Controls.Add($box)

        $ok = New-Object System.Windows.Forms.Button
        $ok.Text = '确定'
        $ok.DialogResult = [System.Windows.Forms.DialogResult]::OK
        $ok.Location = New-Object System.Drawing.Point(312, 112)
        $ok.Size = New-Object System.Drawing.Size(84, 28)
        $form.Controls.Add($ok)

        $cancel = New-Object System.Windows.Forms.Button
        $cancel.Text = '取消'
        $cancel.DialogResult = [System.Windows.Forms.DialogResult]::Cancel
        $cancel.Location = New-Object System.Drawing.Point(404, 112)
        $cancel.Size = New-Object System.Drawing.Size(84, 28)
        $form.Controls.Add($cancel)

        $form.AcceptButton = $ok
        $form.CancelButton = $cancel
        $form.Add_Shown({ $box.Focus() })

        $result = $form.ShowDialog()
        $key = $box.Text
        $form.Dispose()

        if ($result -ne [System.Windows.Forms.DialogResult]::OK) {
            Write-Log 'dialog cancelled by user'
            break
        }
        if ([string]::IsNullOrWhiteSpace($key)) {
            Write-Log 'empty key rejected'
            [System.Windows.Forms.MessageBox]::Show('Key is empty; nothing started.', 'GeoTree DeepSeek') | Out-Null
            continue
        }
    }

    Write-Log "key accepted (length=$($key.Length)); starting batch workers=$workers"
    $env:DEEPSEEK_API_KEY = $key
    $env:GEOTREE_DEEPSEEK_APPROVED = '1'
    $env:CREATE30_WORKERS = $workers
    try {
        & python -u scripts/run_deepseek_create30_parallel.py *>> $batchLog
        $code = $LASTEXITCODE
        Write-Log "batch exited code=$code"
    } catch {
        Write-Log "batch launch error: $($_.Exception.Message)"
        $code = -1
    } finally {
        Remove-Item Env:DEEPSEEK_API_KEY -ErrorAction SilentlyContinue
        Remove-Item Env:GEOTREE_DEEPSEEK_APPROVED -ErrorAction SilentlyContinue
        Remove-Item Env:CREATE30_WORKERS -ErrorAction SilentlyContinue
        $lastKey = $key
        $key = $null
    }
}

Write-Log 'prompt script end'
