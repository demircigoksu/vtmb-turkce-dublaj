# Vampire: The Masquerade - Bloodlines Turkce Dublaj kurucu
# Kullanim: KUR.bat (oyun klasorunu kendisi bulur) ya da: powershell -File kur.ps1 [-Oyun "D:\...\Vampire The Masquerade - Bloodlines"] [-Kaldir]
param([string]$Oyun = "", [switch]$Kaldir)
$ErrorActionPreference = "Stop"
$Burasi = Split-Path -Parent $MyInvocation.MyCommand.Path
$Kaynak = Join-Path $Burasi "sesler"

function Oyun-Bul {
    $adaylar = @()
    foreach ($k in "HKLM:\SOFTWARE\WOW6432Node\Valve\Steam", "HKCU:\Software\Valve\Steam") {
        try { $p = (Get-ItemProperty $k -ErrorAction Stop); if ($p.InstallPath) { $adaylar += $p.InstallPath }; if ($p.SteamPath) { $adaylar += $p.SteamPath } } catch {}
    }
    $kutuphaneler = @()
    foreach ($s in $adaylar | Select-Object -Unique) {
        $kutuphaneler += $s
        $vdf = Join-Path $s "steamapps\libraryfolders.vdf"
        if (Test-Path $vdf) { Select-String $vdf -Pattern '"path"\s+"([^"]+)"' -AllMatches | ForEach-Object { $_.Matches } | ForEach-Object { $kutuphaneler += ($_.Groups[1].Value -replace '\\\\', '\') } }
    }
    foreach ($l in $kutuphaneler | Select-Object -Unique) {
        $g = Join-Path $l "steamapps\common\Vampire The Masquerade - Bloodlines"
        if (Test-Path (Join-Path $g "Unofficial_Patch")) { return $g }
    }
    return ""
}

if (-not $Oyun) { $Oyun = Oyun-Bul }
if (-not $Oyun -or -not (Test-Path (Join-Path $Oyun "Unofficial_Patch"))) {
    Write-Host "Oyun klasoru bulunamadi ya da icinde Unofficial_Patch yok." -ForegroundColor Red
    Write-Host "Bu dublaj Unofficial Patch kurulu oyuna kurulur. Klasoru elle vermek icin:"
    Write-Host '  KUR.bat "D:\SteamLibrary\steamapps\common\Vampire The Masquerade - Bloodlines"'
    exit 1
}
$Hedef = Join-Path $Oyun "Unofficial_Patch\sound\character\dlg"
$Yedek = Join-Path $Oyun "Unofficial_Patch\_turkce_dublaj_yedek"
$Kayit = Join-Path $Oyun "Unofficial_Patch\_turkce_dublaj_kurulum.txt"

if ($Kaldir) {
    if (-not (Test-Path $Kayit)) { Write-Host "Kurulu Turkce dublaj bulunamadi."; exit 0 }
    $n = 0
    foreach ($r in Get-Content $Kayit -Encoding UTF8) {
        if (-not $r) { continue }
        $h = Join-Path $Hedef $r; $y = Join-Path $Yedek $r
        if (Test-Path $y) { Copy-Item $y $h -Force } else { Remove-Item $h -Force -ErrorAction SilentlyContinue }
        $n++
    }
    Remove-Item $Kayit -Force; Remove-Item $Yedek -Recurse -Force -ErrorAction SilentlyContinue
    Write-Host "$n dosya eski haline dondu. Turkce dublaj kaldirildi." -ForegroundColor Green
    exit 0
}

if (-not (Test-Path $Kaynak)) { Write-Host "sesler klasoru bulunamadi. Arsivi tam actiginizdan emin olun." -ForegroundColor Red; exit 1 }
if (Test-Path $Kayit) { Write-Host "Dublaj zaten kurulu. Yeniden kurmak icin once KALDIR.bat calistirin." -ForegroundColor Yellow; exit 0 }
Write-Host "Oyun: $Oyun"
$dosyalar = Get-ChildItem $Kaynak -Recurse -File
$liste = New-Object System.Collections.Generic.List[string]
$i = 0
foreach ($f in $dosyalar) {
    $r = $f.FullName.Substring($Kaynak.Length + 1)
    $h = Join-Path $Hedef $r
    if (Test-Path $h) { $y = Join-Path $Yedek $r; New-Item -ItemType Directory (Split-Path $y) -Force | Out-Null; if (-not (Test-Path $y)) { Copy-Item $h $y } }
    New-Item -ItemType Directory (Split-Path $h) -Force | Out-Null
    Copy-Item $f.FullName $h -Force
    $liste.Add($r); $i++
    if ($i % 500 -eq 0) { Write-Host "  $i / $($dosyalar.Count)" }
}
[IO.File]::WriteAllLines($Kayit, $liste, (New-Object Text.UTF8Encoding $false))
Write-Host "$i Turkce ses kuruldu. Ustune yazilan dosyalarin yedegi: Unofficial_Patch\_turkce_dublaj_yedek" -ForegroundColor Green
Write-Host "Kaldirmak icin KALDIR.bat"
