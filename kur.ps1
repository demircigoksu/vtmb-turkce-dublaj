# Vampire: The Masquerade - Bloodlines Turkce Dublaj kurucu (v1.1.0)
# Kullanim: KUR.bat (oyun klasorunu kendisi bulur) ya da: powershell -File kur.ps1 [-Oyun "D:\...\Vampire The Masquerade - Bloodlines"] [-Kaldir]
# v1.0.2: "sinematik" klasoru (ara sahne sesleri) de kurulur. Eski surum kuruluysa once o kaldirilir, sonra yenisi kurulur.
param([string]$Oyun = "", [switch]$Kaldir)
$ErrorActionPreference = "Stop"
$Burasi = Split-Path -Parent $MyInvocation.MyCommand.Path
# arsivdeki klasor -> Unofficial_Patch altindaki hedef
$Kokler = [ordered]@{ "sesler" = "sound\character\dlg"; "sinematik" = "sound\cinematic" }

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
$UP = Join-Path $Oyun "Unofficial_Patch"
$Yedek = Join-Path $UP "_turkce_dublaj_yedek"
$Kayit = Join-Path $UP "_turkce_dublaj_kurulum.txt"
$SurumDosya = Join-Path $UP "_turkce_dublaj_surum.txt"   # v1.1.0: kurulum programi guncellemeyi bununla anlar

function Kaldir-Hepsi {
    # kayit satiri: "sound\..." (v1.0.2) ya da eski surumde dlg klasorune gore goreli yol (v1.0 / v1.0.1)
    if (-not (Test-Path $Kayit)) { return 0 }
    $n = 0
    foreach ($r in Get-Content $Kayit -Encoding UTF8) {
        if (-not $r) { continue }
        $yeni = $r.StartsWith("sound\")
        $g = if ($yeni) { $r } else { Join-Path "sound\character\dlg" $r }
        $h = Join-Path $UP $g
        $y = if ($yeni) { Join-Path $Yedek $g } else { Join-Path $Yedek $r }
        if (Test-Path $y) { Copy-Item $y $h -Force } else { Remove-Item $h -Force -ErrorAction SilentlyContinue }
        $n++
    }
    Remove-Item $Kayit -Force; Remove-Item $SurumDosya -Force -ErrorAction SilentlyContinue; Remove-Item $Yedek -Recurse -Force -ErrorAction SilentlyContinue
    return $n
}

if ($Kaldir) {
    if (-not (Test-Path $Kayit)) { Write-Host "Kurulu Turkce dublaj bulunamadi."; exit 0 }
    $n = Kaldir-Hepsi
    Write-Host "$n dosya eski haline dondu. Turkce dublaj kaldirildi." -ForegroundColor Green
    exit 0
}

if (-not (Test-Path (Join-Path $Burasi "sesler"))) { Write-Host "sesler klasoru bulunamadi. Arsivi tam actiginizdan emin olun." -ForegroundColor Red; exit 1 }
Write-Host "Oyun: $Oyun"
if (Test-Path $Kayit) {
    Write-Host "Onceki Turkce dublaj surumu bulundu, once o kaldiriliyor..." -ForegroundColor Yellow
    $n = Kaldir-Hepsi; Write-Host "  $n dosya eski haline dondu."
}
$liste = New-Object System.Collections.Generic.List[string]
$i = 0
foreach ($k in $Kokler.Keys) {
    $Kaynak = Join-Path $Burasi $k
    if (-not (Test-Path $Kaynak)) { continue }
    foreach ($f in Get-ChildItem $Kaynak -Recurse -File) {
        $g = Join-Path $Kokler[$k] $f.FullName.Substring($Kaynak.Length + 1)
        $h = Join-Path $UP $g
        if (Test-Path $h) { $y = Join-Path $Yedek $g; New-Item -ItemType Directory (Split-Path $y) -Force | Out-Null; if (-not (Test-Path $y)) { Copy-Item $h $y } }
        New-Item -ItemType Directory (Split-Path $h) -Force | Out-Null
        Copy-Item $f.FullName $h -Force
        $liste.Add($g); $i++
        if ($i % 500 -eq 0) { Write-Host "  $i dosya" }
    }
}
[IO.File]::WriteAllLines($Kayit, $liste, (New-Object Text.UTF8Encoding $false))
[IO.File]::WriteAllText($SurumDosya, "1.1.0", (New-Object Text.UTF8Encoding $false))
Write-Host "$i Turkce ses kuruldu. Ustune yazilan dosyalarin yedegi: Unofficial_Patch\_turkce_dublaj_yedek" -ForegroundColor Green
Write-Host "Kaldirmak icin KALDIR.bat"
