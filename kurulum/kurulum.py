# VtMB Turkce Kurulum Sihirbazi
# Temiz Steam/GOG kurulumuna sirasiyla: Unofficial Patch -> Turkce yama (+fontlar) -> (istege bagli) DXVK -> Turkce dublaj.
# Baskalarinin dosyalari bu programin icinde DAGITILMAZ: UP ve Turkce yama resmi sayfalarindan indirilir,
# program Indirilenler klasorune inen dosyayi bulup kurar. Her adim once yedek alir ve geri alinabilir.
import ctypes, hashlib, json, os, queue, re, shutil, subprocess, sys, tarfile, tempfile, threading, time, urllib.request, webbrowser, zipfile, winreg
from pathlib import Path

SURUM = "1.1.0"
UA = {"User-Agent": "VTMB-Turkce-Kurulum/" + SURUM}
UP_SAYFA = "https://www.moddb.com/mods/vtmb-unofficial-patch/downloads"
TR_SAYFA = "https://www.nexusmods.com/vampirebloodlines/mods/357?tab=files"
DXVK_API = "https://api.github.com/repos/doitsujin/dxvk/releases/latest"
DUBLAJ_API = "https://api.github.com/repos/demircigoksu/vtmb-turkce-dublaj/releases"
PROJE = "https://github.com/demircigoksu/vtmb-turkce-dublaj"
# Dublajin seslendirildigi Turkce yamanin (UP 11.5 icin Turkce yama) dosya imzalari
TR_IMZA = {"santa monica/mercurio.dlg": "89D01AD38A3190DFD04F8FFBD4CEAC6316C6125804B0BDE9AC7FB588501A3C8A",
           "santa monica/therese.dlg": "7281AA0F253E8B932A7A4F45968FD148BEF2CB96230FAB3833D3B2DEC1000980",
           "santa monica/copper.dlg": "2EAE790685FFB5F0AB90111510985CA9C8BDEB295D44649CBAE098D7531AF3CB",
           "main characters/jack_tutorial.dlg": "5CE3A076FFB313745B7AB7B8E42D34E610939A5A6038CF116D2AEE305A23259E"}
KOKLER = {"sesler": "sound/character/dlg", "sinematik": "sound/cinematic"}
INDIR = Path(os.environ.get("USERPROFILE", str(Path.home()))) / "Downloads"
ARSIV_UZ = (".zip", ".rar", ".7z")
YEDEK_KOK = "_turkce_kurulum_yedek"

# ---------------------------------------------------------------- yardimcilar
def oyun_bul():
    yollar = []
    for kok, anahtar in ((winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam"), (winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam")):
        for ad in ("InstallPath", "SteamPath"):
            try:
                with winreg.OpenKey(kok, anahtar) as k: yollar.append(Path(winreg.QueryValueEx(k, ad)[0]))
            except OSError: pass
    kut = []
    for s in yollar:
        kut.append(s); v = s / "steamapps" / "libraryfolders.vdf"
        if v.exists():
            kut += [Path(m.replace("\\\\", "\\")) for m in re.findall(r'"path"\s+"([^"]+)"', v.read_text(encoding="utf-8", errors="ignore"))]
    for l in kut:
        g = l / "steamapps" / "common" / "Vampire The Masquerade - Bloodlines"
        if (g / "vampire.exe").exists(): return g
    for anahtar in (r"SOFTWARE\WOW6432Node\GOG.com\Games\1207659240", r"SOFTWARE\GOG.com\Games\1207659240"):
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, anahtar) as k:
                g = Path(winreg.QueryValueEx(k, "path")[0])
                if (g / "vampire.exe").exists(): return g
        except OSError: pass
    return None

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest().upper()

def up_surum(oyun):
    r = Path(oyun) / "VTMBup-readme.txt"
    if not (Path(oyun) / "Unofficial_Patch").is_dir(): return None
    if r.exists():
        m = re.search(r"^v(\d+\.\d+)", r.read_text(encoding="latin-1", errors="ignore"), re.M)
        if m: return m.group(1)
    return "?"

def tr_durum(oyun):
    """('birebir'|'farkli'|None, aciklama)"""
    dlg = Path(oyun) / "Unofficial_Patch" / "dlg"
    if not dlg.is_dir(): return None, "Türkçe yama yok"
    tut = sum(1 for r, h in TR_IMZA.items() if (dlg / r).exists() and sha(dlg / r) == h)
    if tut == len(TR_IMZA): return "birebir", "dublajın yapıldığı Türkçe yama kurulu"
    ornek = dlg / "santa monica" / "mercurio.dlg"
    if ornek.exists():
        t = ornek.read_bytes()[:4000].decode("cp1254", "ignore")
        if re.search(r"[çğışöüÇĞİŞÖÜ]|\b(ve|bir|için|değil)\b", t): return "farkli", "başka bir Türkçe yama sürümü kurulu, bazı altyazılar sesle birebir tutmayabilir"
    return None, "Türkçe yama yok"

def dublaj_durum(oyun):
    k = Path(oyun) / "Unofficial_Patch" / "_turkce_dublaj_kurulum.txt"
    if not k.exists(): return 0
    return sum(1 for s in k.read_text(encoding="utf-8", errors="ignore").splitlines() if s.strip())

def surum_no(x):
    return tuple(int(p) for p in re.findall(r"\d+", x or "")[:3])

def dublaj_surum(oyun):
    """kurulu dublajin surumu; v1.1.0'dan once surum yazilmiyordu, o zaman None"""
    p = Path(oyun) / "Unofficial_Patch" / "_turkce_dublaj_surum.txt"
    try: return p.read_text(encoding="utf-8-sig").strip() or None
    except OSError: return None

def yeni_surumler():
    """GitHub'daki en yeni dublaj paketi ve kurulum programi surumu"""
    rels = json.load(urllib.request.urlopen(urllib.request.Request(DUBLAJ_API, headers=UA), timeout=15))
    ses = []; exe = []
    for r in rels:
        if r.get("draft") or r.get("prerelease"): continue
        for x in r["assets"]:
            m = re.fullmatch(r"VTMB_Turkce_Dublaj_v([\d.]+)\.zip", x["name"])
            if m: ses.append(m.group(1))
            if x["name"] == "VTMB_Turkce_Kurulum.exe": exe.append(r["tag_name"].lstrip("v"))
    return {"dublaj": max(ses, key=surum_no, default=None), "program": max(exe, key=surum_no, default=None)}

def yedekle_kopyala(kaynak, hedef, yedek_dizin, kayit):
    """kaynak dosyayi hedefe kopyalar, hedefte varsa once yedek_dizine alir, kayda goreli yolu yazar"""
    hedef = Path(hedef)
    if hedef.exists():
        y = Path(yedek_dizin) / kayit["goreli"](hedef)
        if not y.exists():
            y.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(hedef, y)
    hedef.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(kaynak, hedef)
    kayit["liste"].append(str(kayit["goreli"](hedef)))

def geri_al(oyun, ad):
    """YEDEK_KOK/ad altindaki kayda gore kurulan dosyalari siler ya da yedekten geri koyar"""
    oyun = Path(oyun); kd = oyun / YEDEK_KOK / ad; kf = kd / "kurulan.txt"
    if not kf.exists(): return 0
    n = 0
    for r in kf.read_text(encoding="utf-8").splitlines():
        if not r: continue
        h = oyun / r; y = kd / "dosyalar" / r
        if y.exists(): shutil.copy2(y, h)
        elif h.exists(): h.unlink()
        n += 1
    shutil.rmtree(kd, ignore_errors=True)
    return n

def yedi_zip():
    for p in (r"C:\Program Files\7-Zip\7z.exe", r"C:\Program Files (x86)\7-Zip\7z.exe"):
        if Path(p).exists(): return p
    b = Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / "7z" / "7z.exe"
    return str(b) if b.exists() else None

def arsiv_ac(arsiv, hedef):
    arsiv = Path(arsiv)
    if arsiv.suffix.lower() == ".zip":
        with zipfile.ZipFile(arsiv) as z: z.extractall(hedef)
        return
    z7 = yedi_zip()
    if not z7: raise RuntimeError("Bu arşivi açmak için 7-Zip gerekli (7-zip.org).")
    r = subprocess.run([z7, "x", "-y", "-o" + str(hedef), str(arsiv)], capture_output=True, creationflags=0x08000000)
    if r.returncode != 0: raise RuntimeError("Arşiv açılamadı: " + arsiv.name)

def indirilen_bekle(desen, baslangic, iptal, sure=3600):
    """Indirilenler klasorune baslangictan sonra inen ve boyutu duran, desene uyan dosyayi dondurur"""
    son = time.time() + sure
    while time.time() < son and not iptal.is_set():
        aday = [p for p in INDIR.glob("*") if p.is_file() and p.stat().st_mtime >= baslangic - 2
                and desen(p) and not p.name.lower().endswith((".crdownload", ".part", ".tmp", ".download"))]
        for p in sorted(aday, key=lambda x: -x.stat().st_mtime):
            b1 = p.stat().st_size; time.sleep(3)
            if p.exists() and p.stat().st_size == b1 and b1 > 0: return p
        time.sleep(2)
    return None

def indir(url, hedef, ilerleme):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        top = int(r.headers.get("Content-Length") or 0); n = 0
        with open(hedef, "wb") as f:
            while True:
                b = r.read(1 << 20)
                if not b: break
                f.write(b); n += len(b)
                if top: ilerleme(n / top)
    return hedef

def font_kur(dosya):
    """yonetici izni gerektirmeden kullanici icin font kurar"""
    d = Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "Windows" / "Fonts"; d.mkdir(parents=True, exist_ok=True)
    h = d / Path(dosya).name; shutil.copy2(dosya, h)
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows NT\CurrentVersion\Fonts") as k:
        winreg.SetValueEx(k, Path(dosya).stem + " (TrueType)", 0, winreg.REG_SZ, str(h))
    ctypes.windll.gdi32.AddFontResourceW(str(h))
    ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x001D, 0, 0, 2, 1000, None)

# ---------------------------------------------------------------- kurulum adimlari
def up_kur(oyun, exe, log):
    log(f"Unofficial Patch kurucusu açılıyor: {exe.name}. Kurulum klasörü olarak oyun klasörünü seçin:\n  {oyun}")
    subprocess.run([str(exe)])
    v = up_surum(oyun)
    if not v: raise RuntimeError("Unofficial Patch kurulmamış görünüyor (Unofficial_Patch klasörü yok).")
    return v

def tr_kur(oyun, arsiv, log):
    oyun = Path(oyun); kd = oyun / YEDEK_KOK / "yama"
    if (kd / "kurulan.txt").exists():
        log("Önceki Türkçe yama kurulumu geri alınıyor..."); geri_al(oyun, "yama")
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); log(f"Arşiv açılıyor: {arsiv.name}"); arsiv_ac(arsiv, t)
        kok = hedef = None
        for d in sorted(t.rglob("*"), key=lambda p: len(p.parts)):
            if d.is_dir() and d.name.lower() == "unofficial_patch": kok, hedef = d.parent, oyun; break
            if d.is_dir() and d.name.lower() == "dlg": kok, hedef = d.parent, oyun / "Unofficial_Patch"; break
        if not kok: raise RuntimeError("Arşivde Türkçe yama dosyaları (dlg ya da Unofficial_Patch klasörü) bulunamadı.")
        kayit = {"liste": [], "goreli": lambda h: h.relative_to(oyun)}
        fontlar = [p for p in t.rglob("*") if p.suffix.lower() in (".ttf", ".otf", ".fon")]
        for f in kok.rglob("*"):
            if f.is_file() and f not in fontlar and f.suffix.lower() not in (".url",):
                yedekle_kopyala(f, hedef / f.relative_to(kok), kd / "dosyalar", kayit)
        for f in fontlar:
            try: font_kur(f); log(f"Font kuruldu: {f.name}")
            except Exception as e: log(f"Font kurulamadı ({f.name}): {e}")
        kd.mkdir(parents=True, exist_ok=True)
        (kd / "kurulan.txt").write_text("\n".join(kayit["liste"]), encoding="utf-8")
        log(f"Türkçe yama: {len(kayit['liste'])} dosya kuruldu.")
    return tr_durum(oyun)

def dxvk_kur(oyun, log, ilerleme):
    oyun = Path(oyun); kd = oyun / YEDEK_KOK / "dxvk"
    rel = json.load(urllib.request.urlopen(urllib.request.Request(DXVK_API, headers=UA), timeout=30))
    a = next(x for x in rel["assets"] if x["name"].endswith(".tar.gz") and "native" not in x["name"])
    log(f"DXVK indiriliyor: {a['name']}")
    with tempfile.TemporaryDirectory() as t:
        p = indir(a["browser_download_url"], Path(t) / a["name"], ilerleme)
        with tarfile.open(p) as tf:
            m = next(x for x in tf.getmembers() if x.name.endswith("x32/d3d9.dll"))
            tf.extract(m, t, filter="data") if sys.version_info >= (3, 12) else tf.extract(m, t)
            src = Path(t) / m.name
        kayit = {"liste": [], "goreli": lambda h: h.relative_to(oyun)}
        yedekle_kopyala(src, oyun / "d3d9.dll", kd / "dosyalar", kayit)
        kd.mkdir(parents=True, exist_ok=True)
        (kd / "kurulan.txt").write_text("\n".join(kayit["liste"]), encoding="utf-8")
    log(f"DXVK {rel.get('tag_name','')} kuruldu.")

def dublaj_kaldir(oyun):
    up = Path(oyun) / "Unofficial_Patch"; kayit = up / "_turkce_dublaj_kurulum.txt"; yedek = up / "_turkce_dublaj_yedek"
    if not kayit.exists(): return 0
    n = 0
    for r in kayit.read_text(encoding="utf-8-sig").splitlines():
        if not r: continue
        yeni = r.startswith("sound\\")
        g = r if yeni else "sound\\character\\dlg\\" + r
        h = up / g; y = yedek / (g if yeni else r)
        if y.exists(): shutil.copy2(y, h)
        elif h.exists(): h.unlink()
        n += 1
    kayit.unlink(); shutil.rmtree(yedek, ignore_errors=True); (up / "_turkce_dublaj_surum.txt").unlink(missing_ok=True)
    return n

def dublaj_kur(oyun, zip_yolu, log, ilerleme):
    up = Path(oyun) / "Unofficial_Patch"; yedek = up / "_turkce_dublaj_yedek"
    if (up / "_turkce_dublaj_kurulum.txt").exists():
        log("Önceki dublaj sürümü kaldırılıyor..."); log(f"  {dublaj_kaldir(oyun)} dosya eski haline döndü.")
    liste = []
    with zipfile.ZipFile(zip_yolu) as z:
        ogeler = []
        for i in z.infolist():
            if i.is_dir(): continue
            parca = i.filename.split("/")
            for j, p in enumerate(parca[:-1]):
                if p in KOKLER: ogeler.append((i, KOKLER[p].replace("/", "\\") + "\\" + "\\".join(parca[j + 1:]))); break
        if not ogeler: raise RuntimeError("Dublaj arşivinde ses dosyası bulunamadı.")
        for n, (i, g) in enumerate(ogeler, 1):
            h = up / g
            if h.exists():
                y = yedek / g
                if not y.exists(): y.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(h, y)
            h.parent.mkdir(parents=True, exist_ok=True)
            with z.open(i) as s, open(h, "wb") as d: shutil.copyfileobj(s, d)
            liste.append(g)
            if n % 200 == 0: ilerleme(n / len(ogeler))
    (up / "_turkce_dublaj_kurulum.txt").write_text("\n".join(liste), encoding="utf-8")
    m = re.search(r"_v([\d.]+?)(?:_Nexus)?\.zip$", Path(zip_yolu).name)
    if m: (up / "_turkce_dublaj_surum.txt").write_text(m.group(1), encoding="utf-8")
    log(f"{len(liste)} Türkçe ses kuruldu" + (f", dublaj sürümü {m.group(1)}." if m else "."))
    return len(liste)

def dublaj_zip_bul_ya_da_indir(log, ilerleme):
    yerel = sorted([*INDIR.glob("VTMB_Turkce_Dublaj_v*.zip"), *Path(sys.executable).parent.glob("VTMB_Turkce_Dublaj_v*.zip")],
                   key=lambda p: p.stat().st_mtime, reverse=True)
    yerel = [p for p in yerel if "_Nexus" not in p.name]
    rels = json.load(urllib.request.urlopen(urllib.request.Request(DUBLAJ_API, headers=UA), timeout=30))
    a = None
    for r in rels:
        a = next((x for x in r["assets"] if re.fullmatch(r"VTMB_Turkce_Dublaj_v[\d.]+\.zip", x["name"])), None)
        if a: break
    if a and any(p.name == a["name"] and p.stat().st_size == a["size"] for p in yerel):
        p = next(p for p in yerel if p.name == a["name"]); log(f"Dublaj paketi bulundu: {p}"); return p, False
    if not a:
        if yerel: return yerel[0], False
        raise RuntimeError("Dublaj paketi GitHub'da bulunamadı.")
    log(f"Türkçe dublaj indiriliyor: {a['name']} ({a['size'] // 1048576} MB)")
    h = Path(tempfile.gettempdir()) / a["name"]
    indir(a["browser_download_url"], h, ilerleme)
    return h, True

# ---------------------------------------------------------------- arayuz
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

TEMA = {"koyu": dict(zemin="#141011", panel="#1e1718", cizgi="#3a2c2d", yazi="#ece2d0", soluk="#9c8f85", vurgu="#b5212d", tamam="#3f9b57", uyari="#d08a1e"),
        "acik": dict(zemin="#f3ede4", panel="#fbf8f3", cizgi="#d6cabb", yazi="#211a17", soluk="#6f645c", vurgu="#9e1b26", tamam="#2f7d45", uyari="#a96a0c")}
YAZI = ("Segoe UI", 12); KALIN = ("Segoe UI Semibold", 13); BASLIK = ("Segoe UI Semibold", 17); KUCUK = ("Segoe UI", 11)

def kisa(p, n=58):
    p = str(p); return p if len(p) <= n else p[:3] + "…" + p[-(n - 4):]

class Uygulama(tk.Tk):
    ADIMLAR = [("up", "Unofficial Patch", "Oyunun hata düzeltme yaması. Türkçe yama ve dublaj bunun üstüne kurulur."),
               ("tr", "Türkçe yama ve fontlar", "Altyazı ve diyalog çevirisi. Dublaj bu yamanın metinleriyle seslendirildi."),
               ("dx", "DXVK (isteğe bağlı)", "Yeni ekran kartlarında takılma ve çökmeleri azaltır."),
               ("db", "Türkçe dublaj", "Yapay zekâ ile seslendirilmiş Türkçe konuşmalar. En son kurulur.")]

    def __init__(self):
        super().__init__()
        self.title(f"VtMB Türkçe kurulum {SURUM}"); self.olcek = self.winfo_fpixels("1i") / 96
        self.tema = "koyu"; self.oyun = oyun_bul(); self.k = queue.Queue(); self.mesgul = False; self.iptal = threading.Event()
        self.yeni = {}; self.satir = {}; self.kur_arayuz(); self.yenile(); self.after(100, self.kuyruk)
        threading.Thread(target=self.guncelleme_bak, daemon=True).start()

    def guncelleme_bak(self):
        try: self.k.put(("surum", yeni_surumler()))
        except Exception: pass                                  # internet yoksa sessizce gec

    # ---- yerlesim
    def kur_arayuz(self):
        for w in self.winfo_children(): w.destroy()
        t = TEMA[self.tema]; self.configure(bg=t["zemin"])
        ust = tk.Frame(self, bg=t["zemin"]); ust.pack(fill="x", padx=24, pady=(20, 6))
        tk.Label(ust, text="Vampire: The Masquerade – Bloodlines için Türkçe kurulum", font=BASLIK, bg=t["zemin"], fg=t["yazi"]).pack(side="left")
        tk.Button(ust, text="Açık tema" if self.tema == "koyu" else "Koyu tema", font=KUCUK, relief="flat", bd=0, bg=t["panel"], fg=t["soluk"],
                  activebackground=t["cizgi"], command=self.tema_degis, padx=10, pady=4).pack(side="right")
        tk.Label(self, text="Adımları sırayla yapın. Biten adımın kutusu yeşil tik olur. Her adım dosyaları yedekler ve geri alınabilir.",
                 font=YAZI, bg=t["zemin"], fg=t["soluk"], anchor="w").pack(fill="x", padx=24)
        ok = tk.Frame(self, bg=t["panel"], highlightthickness=1, highlightbackground=t["cizgi"]); ok.pack(fill="x", padx=24, pady=(14, 8))
        tk.Label(ok, text="Oyun klasörü", font=KALIN, bg=t["panel"], fg=t["yazi"]).pack(side="left", padx=14, pady=12)
        self.yol = tk.Label(ok, text=kisa(self.oyun) if self.oyun else "bulunamadı, Değiştir ile seçin", font=YAZI, bg=t["panel"],
                            fg=t["yazi"] if self.oyun else t["uyari"], anchor="w")
        self.yol.pack(side="left", fill="x", expand=True)
        self.dugme(ok, "Değiştir", self.gozat, ikincil=True).pack(side="right", padx=12)
        for kod, ad, acik in self.ADIMLAR:
            f = tk.Frame(self, bg=t["panel"], highlightthickness=1, highlightbackground=t["cizgi"]); f.pack(fill="x", padx=24, pady=4)
            kutu = tk.Label(f, text="", width=2, font=("Segoe UI Symbol", 16, "bold"), bg=t["zemin"], fg=t["zemin"],
                            highlightthickness=2, highlightbackground=t["cizgi"]); kutu.pack(side="left", padx=14, pady=14)
            orta = tk.Frame(f, bg=t["panel"]); orta.pack(side="left", fill="x", expand=True)
            tk.Label(orta, text=ad, font=KALIN, bg=t["panel"], fg=t["yazi"], anchor="w").pack(fill="x")
            durum = tk.Label(orta, text=acik, font=KUCUK, bg=t["panel"], fg=t["soluk"], anchor="w", justify="left", wraplength=int(560 * self.olcek)); durum.pack(fill="x")
            kal = self.dugme(f, "Geri al", lambda k=kod: self.calistir(self.geri_al, k), ikincil=True)
            yap = self.dugme(f, "Kur", lambda k=kod: self.calistir(self.adim, k))
            yap.pack(side="right", padx=(6, 14)); kal.pack(side="right")
            self.satir[kod] = dict(kutu=kutu, durum=durum, yap=yap, kal=kal, acik=acik)
        alt = tk.Frame(self, bg=t["zemin"]); alt.pack(fill="both", expand=True, padx=24, pady=(10, 18))
        st = ttk.Style(self); st.theme_use("clam")
        st.configure("K.Horizontal.TProgressbar", troughcolor=t["panel"], background=t["vurgu"], bordercolor=t["cizgi"], lightcolor=t["vurgu"], darkcolor=t["vurgu"])
        self.cubuk = ttk.Progressbar(alt, style="K.Horizontal.TProgressbar", maximum=1.0); self.cubuk.pack(fill="x")
        self.kayit = tk.Text(alt, height=5, font=("Consolas", 11), bg=t["panel"], fg=t["yazi"], relief="flat", highlightthickness=1,
                             highlightbackground=t["cizgi"], wrap="word", insertbackground=t["yazi"]); self.kayit.pack(fill="both", expand=True, pady=(8, 8))
        sat = tk.Frame(alt, bg=t["zemin"]); sat.pack(fill="x")
        self.dugme(sat, "Oyunu başlat", self.baslat).pack(side="right")
        self.dugme(sat, "Proje sayfası", lambda: webbrowser.open(PROJE), ikincil=True).pack(side="right", padx=8)

    def dugme(self, ana, yazi, komut, ikincil=False):
        t = TEMA[self.tema]
        return tk.Button(ana, text=yazi, command=komut, font=KALIN if not ikincil else YAZI, relief="flat", bd=0, cursor="hand2", padx=16, pady=6,
                         bg=t["panel"] if ikincil else t["vurgu"], fg=t["yazi"] if ikincil else "#ffffff",
                         activebackground=t["cizgi"], activeforeground=t["yazi"], disabledforeground=t["soluk"],
                         highlightthickness=1 if ikincil else 0, highlightbackground=t["cizgi"])

    def tema_degis(self):
        if self.mesgul: return
        eski = self.kayit.get("1.0", "end") if hasattr(self, "kayit") else ""
        self.tema = "acik" if self.tema == "koyu" else "koyu"; self.kur_arayuz(); self.kayit.insert("end", eski.rstrip() + "\n" if eski.strip() else ""); self.yenile()

    # ---- durum
    def isaretle(self, kod, durum, metin, etkin, geri=False, dugme="Kur"):
        t = TEMA[self.tema]; s = self.satir[kod]
        renk = {"tamam": t["tamam"], "uyari": t["uyari"]}.get(durum)
        s["kutu"].config(text="✔" if renk else "", bg=renk or t["zemin"], fg="#ffffff", highlightbackground=renk or t["cizgi"])
        s["durum"].config(text=metin, fg=t["uyari"] if durum == "uyari" else t["soluk"])
        s["yap"].config(text=dugme, state="normal" if etkin and not self.mesgul else "disabled",
                        bg=t["panel"] if renk else t["vurgu"], fg=t["yazi"] if renk else "#ffffff",
                        font=YAZI if renk else KALIN, highlightthickness=1 if renk else 0)
        if geri: s["kal"].pack(side="right")
        else: s["kal"].pack_forget()
        s["kal"].config(state="disabled" if self.mesgul else "normal")

    def yenile(self):
        o = self.oyun
        if not o:
            for kod in self.satir: self.isaretle(kod, None, self.satir[kod]["acik"], False)
            return
        v = up_surum(o)
        if v: self.isaretle("up", "tamam" if v == "11.5" else "uyari", f"Kurulu, sürüm {v}." + ("" if v == "11.5" else " Dublaj 11.5 ile hazırlandı, bu sürümde de çalışır ama bazı satırlar tutmayabilir."), True, dugme="Yeniden kur")
        else: self.isaretle("up", None, self.satir["up"]["acik"], True)
        td, ta = tr_durum(o) if v else (None, "")
        if td: self.isaretle("tr", "tamam" if td == "birebir" else "uyari", ta[0].upper() + ta[1:] + ".", True, geri=(o / YEDEK_KOK / "yama" / "kurulan.txt").exists(), dugme="Yeniden kur")
        else: self.isaretle("tr", None, self.satir["tr"]["acik"] if v else "Önce Unofficial Patch'i kurun.", bool(v))
        if (o / YEDEK_KOK / "dxvk" / "kurulan.txt").exists(): self.isaretle("dx", "tamam", "Kurulu. Sorun çıkarsa Geri al ile kaldırabilirsiniz.", True, geri=True, dugme="Güncelle")
        elif (o / "d3d9.dll").exists(): self.isaretle("dx", None, "Oyunda zaten bir d3d9.dll var (ReShade ya da DXVK). Kurarsanız eskisi yedeklenip değiştirilir.", True)
        else: self.isaretle("dx", None, self.satir["dx"]["acik"], True)
        n = dublaj_durum(o)
        ks = dublaj_surum(o); ys = self.yeni.get("dublaj")
        if n and ys and surum_no(ys) > surum_no(ks): self.isaretle("db", "uyari", f"Güncelleme var: dublaj {ys}. Kurulu olan: {ks or 'eski sürüm'}, {n} ses.", True, geri=True, dugme="Güncelle")
        elif n: self.isaretle("db", "tamam", f"Kurulu, {n} Türkçe ses" + (f", sürüm {ks}." if ks else "."), True, geri=True, dugme="Yeniden kur")
        else: self.isaretle("db", None, self.satir["db"]["acik"] if td else "Önce Türkçe yamayı kurun.", bool(td))

    def gozat(self):
        d = filedialog.askdirectory(title="Vampire The Masquerade - Bloodlines klasörünü seçin")
        if not d: return
        if not (Path(d) / "vampire.exe").exists(): messagebox.showerror("Klasör", "Bu klasörde vampire.exe yok."); return
        self.oyun = Path(d); self.yol.config(text=kisa(d), fg=TEMA[self.tema]["yazi"]); self.yenile()

    # ---- is parcacigi
    def log(self, m): self.k.put(("log", m))
    def ilerle(self, x): self.k.put(("ilerle", x))
    def kuyruk(self):
        try:
            while True:
                tur, v = self.k.get_nowait()
                if tur == "log": self.kayit.insert("end", v + "\n"); self.kayit.see("end")
                elif tur == "ilerle": self.cubuk["value"] = v
                elif tur == "surum":
                    self.yeni = v; self.yenile()
                    if surum_no(v.get("program")) > surum_no(SURUM):
                        self.kayit.insert("end", f"Bu kurulum programının yeni sürümü var: {v['program']} (sizdeki {SURUM}). Proje sayfası düğmesinden indirebilirsiniz.\n"); self.kayit.see("end")
                elif tur in ("bitti", "hata"):
                    self.mesgul = False; self.cubuk["value"] = 0; self.yenile()
                    if tur == "hata": self.kayit.insert("end", "HATA: " + v + "\n"); self.kayit.see("end"); messagebox.showerror("Kurulum", v)
        except queue.Empty: pass
        self.after(150, self.kuyruk)

    def calistir(self, fn, kod):
        if self.mesgul or not self.oyun: return
        ek = None
        if fn == self.adim and kod == "tr":
            c = messagebox.askyesnocancel("Türkçe yama", "Türkçe yama arşivini zaten indirdiniz mi?\n\nEvet: arşiv dosyasını seçin\nHayır: indirme sayfası açılır, indirme bitince kurulum kendiliğinden başlar")
            if c is None: return
            if c:
                ek = filedialog.askopenfilename(title="Türkçe yama arşivi", filetypes=[("Arşiv", "*.zip *.rar *.7z")])
                if not ek: return
        self.mesgul = True; self.iptal.clear(); self.yenile()
        def is_():
            try: fn(kod, ek); self.k.put(("bitti", None))
            except urllib.error.URLError as e: self.k.put(("hata", f"İnternete bağlanılamadı, bağlantıyı kontrol edip tekrar deneyin. ({getattr(e, 'reason', e)})"))
            except Exception as e: self.k.put(("hata", str(e)))
        threading.Thread(target=is_, daemon=True).start()

    def adim(self, kod, ek=None):
        o = self.oyun
        if kod == "up":
            bas = time.time()
            exe = sorted(INDIR.glob("VTMBup*.exe"), key=lambda p: p.stat().st_mtime, reverse=True)
            if exe: self.log(f"İndirilenler klasöründe bulundu: {exe[0].name}"); exe = exe[0]
            else:
                self.log("Unofficial Patch indirme sayfası açılıyor. Oradan kurulum dosyasını (VTMBup...exe) indirin; indirme bitince kurulum kendiliğinden başlar.")
                webbrowser.open(UP_SAYFA)
                exe = indirilen_bekle(lambda p: re.match(r"(?i)vtmbup.*\.exe$", p.name), bas, self.iptal)
                if not exe: raise RuntimeError("Unofficial Patch indirilmedi.")
            self.log(f"Unofficial Patch kuruldu, sürüm {up_kur(o, exe, self.log)}.")
        elif kod == "tr":
            arsiv = Path(ek) if ek else None
            if not arsiv:
                bas = time.time()
                self.log("Türkçe yama sayfası açılıyor. Türkçe yamayı indirin; indirme bitince kurulum kendiliğinden başlar.")
                webbrowser.open(TR_SAYFA)
                arsiv = indirilen_bekle(lambda p: p.suffix.lower() in ARSIV_UZ, bas, self.iptal)
                if not arsiv: raise RuntimeError("Türkçe yama indirilmedi.")
            td, ta = tr_kur(o, arsiv, self.log); self.log(ta[0].upper() + ta[1:] + "." if td else "Uyarı: kurulan dosyalarda Türkçe yama tanınmadı.")
        elif kod == "dx": dxvk_kur(o, self.log, self.ilerle)
        elif kod == "db":
            z, gecici = dublaj_zip_bul_ya_da_indir(self.log, self.ilerle)
            try: dublaj_kur(o, z, self.log, self.ilerle)
            finally:
                if gecici: Path(z).unlink(missing_ok=True)

    def geri_al(self, kod, ek=None):
        if kod == "db": self.log(f"Dublaj kaldırıldı, {dublaj_kaldir(self.oyun)} dosya eski haline döndü.")
        else: self.log(f"{geri_al(self.oyun, {'tr': 'yama', 'dx': 'dxvk'}[kod])} dosya eski haline döndü.")

    def baslat(self):
        if not self.oyun: return
        exe = self.oyun / "vampire.exe"
        args = [str(exe)] + (["-game", "Unofficial_Patch"] if up_surum(self.oyun) else [])
        subprocess.Popen(args, cwd=str(self.oyun))

if __name__ == "__main__":
    try: ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception: pass
    Uygulama().mainloop()
