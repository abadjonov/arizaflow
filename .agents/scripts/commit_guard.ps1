# ArizaFlow commit guard (Antigravity PreToolUse hook)
# `git add` / `git commit` buyruqlarida .env, media/, *.pyc, __pycache__/, celerybeat-schedule
# fayllari repoga tushib qolishining oldini oladi (README §25, §27).
# Xato bo'lsa — fail-open: "{}" qaytaradi va agentni bloklamaydi.

$ErrorActionPreference = 'Stop'

function Write-Result($obj) {
    [Console]::Out.Write(($obj | ConvertTo-Json -Compress))
    exit 0
}

try {
    $raw = [Console]::In.ReadToEnd()
    if ([string]::IsNullOrWhiteSpace($raw)) { Write-Result @{} }
    $payload = $raw | ConvertFrom-Json

    $cmd = $payload.toolCall.args.CommandLine
    if (-not $cmd -or $cmd -notmatch '\bgit\s+(add|commit)\b') { Write-Result @{} }

    $forbidden = '(^|[\\/])\.env(\.(?!example$)[^\\/]*)?$|(^|[\\/])media[\\/]|\.py[cod]$|(^|[\\/])__pycache__[\\/]|celerybeat-schedule'

    # Repo ildizi: agentning cwd'si (hook o'zi .agents/ ichida ishlaydi)
    $repo = if ($payload.cwd) { $payload.cwd } else { (Resolve-Path '..').Path }
    Push-Location $repo
    try {
        $candidates = @()

        # 1) Buyruqda to'g'ridan-to'g'ri ko'rsatilgan yo'llar
        $candidates += ($cmd -split '\s+') | ForEach-Object { $_.Trim('"', "'", ';', ',') } | Where-Object { $_ -and $_ -notmatch '^-' }

        if ($cmd -match '\bgit\s+add\b') {
            # `git add .`, `-A`, `--all`, `-u`: ignore qilinmagan o'zgargan/yangi fayllar
            if ($cmd -match '\bgit\s+add\b.*\s(\.|-A|--all|-u|\*)(\s|;|$)') {
                $candidates += git ls-files --others --modified --exclude-standard 2>$null
            }
        }
        else {
            # `git commit`: allaqachon stage qilinganlar (+ `-a` bo'lsa o'zgargan tracked fayllar)
            $candidates += git diff --cached --name-only 2>$null
            if ($cmd -match '\bgit\s+commit\b.*\s-(a|am|-all)\b') {
                $candidates += git ls-files --modified 2>$null
            }
        }
    }
    finally { Pop-Location }

    $bad = $candidates | Where-Object { $_ -match $forbidden } | Select-Object -Unique
    if ($bad) {
        Write-Result @{
            decision = 'deny'
            reason   = "Commit guard: bu fayllar repoga tushmasligi kerak (README §25): $($bad -join ', '). .gitignore ni tekshiring va 'git restore --staged <fayl>' qiling."
        }
    }
    Write-Result @{}
}
catch {
    [Console]::Out.Write('{}')
    exit 0
}
