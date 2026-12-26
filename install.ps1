$ErrorActionPreference = "Stop"

$tmp = Join-Path $env:TEMP ("specflow_" + [System.Guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $tmp | Out-Null

try {
    git clone --depth 1 https://github.com $tmp

    # Установка для GigaCode (если установлен)
    if (Get-Command gigacode -ErrorAction SilentlyContinue) {
        try { gigacode extensions uninstall specflow | Out-Null } catch {}
        "y" | gigacode extensions install "$tmp\.gigacode\extensions\specflow"
    }

    # Установка для Qwen Code (если установлен)
    if (Get-Command qwen -ErrorAction SilentlyContinue) {
        try { qwen extensions uninstall specflow | Out-Null } catch {}
        "y" | qwen extensions install "$tmp\.qwen\extensions\specflow"
    }

    Write-Host "Установка SpecFlow завершена!" -ForegroundColor Green
}
finally {
    if (Test-Path $tmp) {
        Remove-Item -Recurse -Force $tmp
    }
}
