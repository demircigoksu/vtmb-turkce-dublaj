# Vampire: The Masquerade - Bloodlines Türkçe Dublaj

Vampire: The Masquerade - Bloodlines (2004) için yapay zekâ ile hazırlanmış, gayriresmî Türkçe dublaj modu. Her karakter kendi orijinal sesinin tınısıyla Türkçe konuşur.

## İçerik

- 5.000'i aşkın diyalog satırı Türkçe seslendirildi.
- Oyunun ilk cümlesi olan açılış sahnesindeki yaratıcı fısıltısı da Türkçe (v1.0.2).
- Sayılar, yıllar, fiyatlar ve kodlar Türkçe okunuşuyla seslendirildi (v1.0.3).
- Her karakterin sesi, oyundaki kendi kayıtlarından örnek alınarak klonlandı.
- Satırın duygusu (öfke, korku, sevinç, fısıltı) orijinal kayıttan ölçülüp Türkçe söyleyişe taşındı.
- Gülme, çığlık, nefes gibi sözsüz tepkiler orijinal kayıtta bırakıldı. Konuşmanın başındaki ve sonundaki tepkiler Türkçe satıra eklendi.
- Her satır otomatik kalite kontrolünden geçti: yazıya dökme ile eksik ya da kesik söyleyiş, ses benzerliği, cinsiyet, doğallık ve konuşma hızı ölçüldü. İki denemede de bozuk çıkan az sayıdaki satır orijinal İngilizce sesinde bırakıldı.

## Gereksinimler

- Vampire: The Masquerade - Bloodlines (Steam ya da GOG)
- **Unofficial Patch 11.5 ya da üzeri** (dublaj, Unofficial Patch'in ses klasörüne kurulur)
- Türkçe altyazı için bir Türkçe metin yaması önerilir. Seslendirilen metin, Unofficial Patch Türkçe metniyle eşleştirildi.

Bu paket Unofficial Patch dosyası içermez, yalnızca yeni Türkçe ses dosyalarını içerir. Unofficial Patch'i kendi sitesinden kurmanız gerekir.

## Tek dosyayla kurulum (önerilen)

[Sürümler](https://github.com/demircigoksu/vtmb-turkce-dublaj/releases/latest) sayfasından `VTMB_Turkce_Kurulum.exe` dosyasını indirip çalıştırın. Temiz bir oyun kurulumuna her şeyi sırasıyla kurar, biten her adımın kutusu yeşil tik olur:

1. **Unofficial Patch:** İndirme sayfasını açar. Kurulum dosyası İndirilenler klasörüne inince kendiliğinden başlatır.
2. **Türkçe yama ve fontlar:** İndirme sayfasını açar ya da elinizdeki arşivi seçmenizi ister. Arşivi açıp oyuna kurar, içindeki fontları yönetici izni istemeden yükler. Kurulan yama, dublajın seslendirildiği Türkçe yamayla dosya imzasından karşılaştırılır: birebir aynıysa yeşil tik, farklı bir sürümse sarı tik ve uyarı çıkar (farklı sürümde bazı altyazılar sesle birebir tutmayabilir).
3. **DXVK (isteğe bağlı):** Yeni ekran kartlarında takılma ve çökmeleri azaltır, resmî GitHub sürümünden indirilir.
4. **Türkçe dublaj:** En son kurulur. Paketi bu depodan indirir ve kurar.

Her adım üzerine yazdığı dosyaları yedekler ve **Geri al** ile kaldırılabilir. Unofficial Patch ve Türkçe yama kendi yazarlarına ait olduğu için kurucunun içinde dağıtılmaz, kendi sayfalarından indirilir. Kurucu Windows'ta çalışır, kaynak kodu `kurulum` klasöründedir.

## Elle kurulum

1. Arşivi herhangi bir klasöre açın.
2. `KUR.bat` dosyasını çalıştırın. Oyun klasörünü Steam kütüphanelerinde kendisi bulur.
3. Oyun klasörü bulunamazsa yolu elle verin:
   `KUR.bat "D:\SteamLibrary\steamapps\common\Vampire The Masquerade - Bloodlines"`

Kurucu, üzerine yazdığı Unofficial Patch ses dosyalarının yedeğini `Unofficial_Patch\_turkce_dublaj_yedek` klasörüne alır.

## Güncelleme

Kurulum programıyla kurduysanız yeni `VTMB_Turkce_Kurulum.exe` dosyasını indirip açın ve dublaj satırındaki **Güncelle** düğmesine basın. Elle kurduysanız yeni sürümü indirip `KUR.bat` dosyasını çalıştırın. Kurucu eski sürümü önce kaldırır, sonra yenisini kurar.

## Kaldırma

`KALDIR.bat` dosyasını çalıştırın. Yedeklenen dosyalar geri konur, eklenen Türkçe sesler silinir.

## Sürümler

- **v1.1.0:** 3.927 satır yeni bir ses yöntemiyle baştan seslendirildi. Sesler karakterlerin orijinaline daha çok benziyor ve Türkçe söyleyiş daha doğal. Yeni hali daha iyi olmayan satırlarda önceki ses korundu. Kurulum programı yeni sürüm çıktığında "Güncelle" düğmesi gösteriyor ve Türkçe yama düğmesi doğru sayfayı açıyor.
- **v1.0.4:** Tek dosyalık kurulum sihirbazı (`VTMB_Turkce_Kurulum.exe`): Unofficial Patch, Türkçe yama ve fontlar, isteğe bağlı DXVK ve dublajı sırasıyla kurar, kurulan Türkçe yamanın dublajla uyumunu denetler. Ses dosyaları v1.0.3 ile aynıdır.
- **v1.0.3:** Rakam geçen 74 satır (yıllar, fiyatlar, saatler, kodlar, yüzdeler) yeniden seslendirildi. Rakamlar artık Türkçe okunuşuyla söyleniyor.
- **v1.0.2:** Oyunun ilk cümlesi (açılış sahnesinde yaratıcının fısıltısı, kadın ve erkek yaratıcı için) Türkçe seslendirildi. Kurucu ara sahne seslerini de kuruyor ve eski sürümü kendisi kaldırıp yenisini kuruyor.
- **v1.0.1:** Nexus Mods için betiksiz paket.
- **v1.0:** İlk sürüm.

## Nasıl yapıldı

- Ses klonlama ve seslendirme: VoxCPM2 (v1.1.0'dan itibaren), Chatterbox (çok dilli) ve ses dönüştürme
- Duygu ölçümü: emotion2vec, gülme ve tepki tespiti: AudioSet sınıflandırıcısı
- Kalite kontrolü: Whisper (yazıya dökme), wav2vec2 (cinsiyet), SQUIM (doğallık)

Hazırlayan: Göksu Demirci. Proje sayfası ve diğer çalışmalar: [goksudemirci.tech](https://goksudemirci.tech/#vampire-bloodlines-turkce-dublaj)

Aynı yöntemle hazırlanan diğer dublaj: [Black Mesa Türkçe Dublaj](https://github.com/demircigoksu/blackmesa-turkce-dublaj)

Diğer indirme yerleri: [Nexus Mods](https://www.nexusmods.com/vampirebloodlines/mods/462) ve [ModDB](https://www.moddb.com/downloads/turkish-ai-voice-dub-turkce-dublaj)

## Lisans ve izinler

Kişisel kullanım, dublajlı oynanış videosu ve link paylaşımı serbesttir. Dosyalar yazılı izin olmadan başka bir siteye ya da atölyeye yüklenemez, satılamaz, başka bir pakete eklenemez ve yapay zekâ eğitiminde kullanılamaz. Bu kural önceki sürümler için de geçerlidir. Ayrıntılar [LICENSE](LICENSE) dosyasındadır.

## Yasal not

Bu, ticari olmayan, gayriresmî bir hayran çalışmasıdır. Oyun, karakterler ve orijinal seslendirmeler hak sahiplerine aittir; bu mod onlarla bağlantılı değildir ve onlar tarafından onaylanmamıştır. Türkçe sesler yapay zekâ ile üretilmiştir ve orijinal seslendirme sanatçılarının kendi performansları değildir. Hak sahiplerinden ya da seslendirme sanatçılarından gelecek kaldırma talepleri hemen yerine getirilir.
