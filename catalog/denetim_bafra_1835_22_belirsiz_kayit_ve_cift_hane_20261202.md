# BAFRA 1835 NFS ÇALIŞMASI — KAYNAK TÜRÜ VE HANE DENETİMİ

Kaynak: `1835 bafra köyleri nufus sayımı (Otomatik kaydedildi)(1).xlsx`, `tüm köyler` sekmesi. Karşılaştırma: NFS.d.972 etiketli mevcut tarihî yerleşim/sülale katalogları.

**Kapsam:** 1.851 hane/lakap satırı, 94 kaynak yerleşim/başlık. Önceki ad eşleştirmesinde 38 başlık birebir, 34 güçlü tarihî yazım varyantı, 22 başlık ise doğrulama gerektirir. Bu kaynak türü ayrımı **son 22 başlığa** aittir.

| Kayıt türü | Başlık sayısı | Hane/lakap satırı |
|---|---:|---:|
| ÇİFTLİK | 6 | 50 |
| GÖÇEBE TAİFE | 3 | 76 |
| İDARE / DAİRE | 2 | 24 |
| TARİHÎ MAHALLE | 1 | 34 |
| AD / YERLEŞİM EŞLEŞMESİ TEYİTSİZ | 10 | 165 |
| **TOPLAM** | **22** | **349** |

## Kaynak başlıkları ve denetim kararı

### ÇİFTLİK
- Engiz Çiftlik-i Mutasarrıf Memiş Paşa: 19 kaynak satırı
- Gulam Çiftlik-i Mutasarrıf Tahir Ağa: 6 kaynak satırı
- İğve Çiftlik-i Mutasarrıf Tarih Ağa: 2 kaynak satırı
- Kalınbıçak Çiftlik-i Mutasarrıf Tahir Ağa: 3 kaynak satırı
- Kara Arslan Çiftlik-i Mutasarrıf Ahmed Bey: 5 kaynak satırı
- Karaköy Çiftlik-i Mutasarrıf Ahmed Bey: 15 kaynak satırı

### GÖÇEBE TAİFE
- Erkad Taifesi Bafra'da Kain: 38 kaynak satırı
- Laz Taifesi Ötegeçeden Göçebe: 9 kaynak satırı
- Sivaslı Göçebe Taifeleri Orta Geçe: 29 kaynak satırı

### İDARE / DAİRE
- Daire-i Ayan Bafra: 11 kaynak satırı
- Memiş Paşa Dairesi: 13 kaynak satırı

### TARİHÎ MAHALLE
- Hacı Şaban Mahallesi: 34 kaynak satırı

### AD / YERLEŞİM EŞLEŞMESİ TEYİTSİZ
- Ceman Hadis: 4 kaynak satırı
- Cuma Hariz: 13 kaynak satırı
- Çavşur (Esençay): 40 kaynak satırı
- Domuzağılı (Esenler-Esentepe): 7 kaynak satırı
- Gelemağrı: 12 kaynak satırı
- İlalan (Elalan): 38 kaynak satırı
- İnözü: 11 kaynak satırı
- Kaygusuz (Gaygusuz): 13 kaynak satırı
- Killik (Çandır): 12 kaynak satırı
- Tecibeyli: 15 kaynak satırı

## Aynı yerleşimde yinelenen hane numaraları

- **AYAZMA (İKİZPINAR), HANE 14:** Excel 52. satır `İmam oğlu Mehmed`; 53. satır `Tonba Hasan`.
- **EYNEGAZİ, HANE 13:** Excel 534. satır `Çavuşoğlu Mustafa`; 545. satır `Sipahi oğlu İbrahim`.
- **YAKA MAHALLESİ, HANE 1:** Excel 1790. satır `Kabaoğlu İbrahim`; 1803. satır `Mahalle imamı Hafız Salih Efendi`.

Bu üç çift **otomatik hata veya mükerrer sayılmamalıdır**. Aynı hanede birden fazla kişi olabilir, farklı hane cetvelleri/ek kayıtlar olabilir. Asıl defter varak görüntüsü karşılaştırılmadan hane numarası veya kişi silinmemelidir.

## Sınırlamalar

1. 1835 başlıklı Excel ile `BOA NFS.d.972` etiketli site dizininin her hane bazında aynı kayıt olup olmadığı henüz doğrulanmamıştır.
2. 10 teyitsiz yerleşim başlığı için tarihî yazım, divan, mahalle ve bugünkü köy aidiyeti asıl kaynakla doğrulanmalıdır.
3. Çiftlik, taife ve paşa dairesi başlıklarına doğrulanmadan nokta/koordinat verilmemeli, ayrı yeni köy kartı açılmamalıdır.
4. Bu denetim yeni 349 sülale ya da yeni 22 köy tespiti değildir; kaynak veri sınıflamasıdır.

İlgili karşılaştırma dosyaları: `catalog/bafra_1835_29_tarihi_ad_eslesme_denetimi_20261202.ndjson`, `catalog/bafra_1835_ikinci_45_yerlesim_ad_denetimi_20261202.ndjson`.

## 2 Aralık 2026 — NFS.d.990 ile dış kaynak kontrolü

Bağımsız yerleşim nüfusu tablosuyla **on tarihî ad** kaynak düzeyinde doğrulandı: Hacı Şaban Mahallesi, Gelemağri, Kaygusuz, Cuma Harızı, İl Alanı, İnözü, Domuzağılı, Çağşur, Killik, Tacir Beylü. Bunların 1835 Excel'deki kayıtlara kesin hane özdeşliği henüz kurulmadı.

- `BOA NFS.d.990`: 1834–1835 ilk kayıtları 1.855 hane, 6.440 erkek; 11 mahalle ve 83 köy. Kaynak: https://dergipark.org.tr/tr/download/article-file/2054070 (tablo, s.136–138).
- **İl Alanı 37 hane / 150 erkek**, **Elalanı 27 hane / 109 erkek** iki ayrı tarihî başlıktır; birbirine karıştırılmamalıdır.
- **Killik 11 hane / 43 erkek**, **Kelikler 14 hane / 37 erkek** iki ayrı başlıktır; Killik = Kellek varsayımı yanlıştır.
- **Hacı Şaban Mahallesi 32 hane / 63 erkek**, Excelde 34 kaynak satırı bulunur; bunlar doğrudan birebir eşitlenmez.
- Ayrıca NFS.d.990'da **Hamam Harızı 4 hane / 13 erkek** bağımsız tarihî kayıt olarak doğrulandı. Excel'deki **Ceman Hadis 4 hane** için güçlü adaydır: Piroğlu ve Çoroğlu ortak, Demetoğlu/Dümenoğlu yakın okuma; asıl defter varak kontrolü bekler.
- Aynı tarihî yerleşim ismi farklı NFS defterlerinde bulunabilir; NFS.d.972 satırları değiştirilmedi.

Sitedeki mevcut fihrist ekranına `catalog/bafra_nfs990_1834_on_tarihi_kayit_20261202.ndjson` eklendi (11 tarihî kayıt). Modern mahalle/köy koordinatı verilmedi. Denetimin ilk 22 belirsiz başlığından **10'unda tarihî ad doğrulandı**; 1'inde güçlü karşılık adayı var, diğer 11'inde asıl defter ve coğrafî eşleştirme bekliyor.
