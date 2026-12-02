# Çarşamba 1834 — 128 sekme / hane–erkek nüfus denetimi

**Kaynak:** `çarşamba 1834 (Otomatik kaydedildi)(1).xlsx`, 128 çalışma sayfası.

Excel `openpyxl` salt-okunur olarak, her çalışma sayfasında `reset_dimensions()` uygulanıp bütün satırlar taranarak incelendi.

## Teknik tarama sonuçları

- 128 sekmenin **123** tanesinde `Hane` biçiminde sayısal özet, **119** tanesinde `Nüfus` biçiminde sayısal özet okundu.
- Bu özetlerin **1.914 hane**, **4.988 erkek nüfus** toplamı vardır; **aynı dosyadaki tekrarlanan/alt bölümlere ait başlıklar ve farklı tipte sayfalar ayrıştırılmadan tüm bu toplamlar Çarşamba kazasının kesin nüfusu kabul edilmez.**
- Kaynaktaki numaralı `Hane N` etiketlerinin son numarası ile sayfa başındaki hane toplamı karşılaştırıldığında 7 sekmede uyuşmazlık görülür. Bunların içinde `dikencik` tek sekme içinde iki ayrı başlık taşıdığı için düz çizgide hata sayılamaz.
- Şahıs sayısı karşılaştırması, dördüncü sütundaki numarayla başlayan şahıs satırlarının yaklaşık sayımıdır. Dipnot, tevellüd/fevt, iki başlıklı sayfa veya yıldızlı ek kişi bulunabilir. Bu nedenle aşağıdaki 13 fark **tarama uyarısıdır, kesin sayım hatası değildir**.

## Hane toplamı ile görünen en büyük hane numarası farklı sekmeler

| Tarihî başlık | Yazılı hane toplamı | Gözlenen son hane numarası | Yazılı nüfus | Numaralı şahıs satırı |
|---|---:|---:|---:|---:|
| AKKUZULU | 17 | 18 | 48 | 48 |
| CACİL / PAŞAYAZI | 15 | 14 | 32 | 32 |
| KUŞDOĞANLI | 21 | 20 | 62 | 62 |
| KÜÇÜK YAYKIN | 17 | 16 | 57 | 47 |
| KÜRTÜN | 18 | 19 | 37 | 37 |
| NAMAZLU | 19 | 18 | 64 | 64 |
| DİKENCİK | 11 | 13 | 41 | 70 |

**Dikencik istisnası:** `dikencik` sekmesi 1–54. satırlarda **11 hane, 41 erkek** ve 56. satırdan itibaren yeniden başlayan **13 hane, 29 erkek** başlığına sahiptir. İlk bölümün mevcut `catalog/carsamba_1834_tercume_122_karye_sulale_parca_3_20261119.ndjson` kaydında bulunduğu doğrulandı. İkinci bölümü yeni bağımsız yerleşim olarak değil, ayrı **kaynak bölümü** olarak işledik.

**Topulca istisnası:** `sefelüÜlyaYKKavacık` sekmesinde 57–70. satırlarda **Yukarı Kavacık'ın mahallesi Topulca** başlığı vardır: 3 hane, 9 erkek. Ana Yukarı Kavacık 13 hane/45 erkek ile **birleştirilmedi**. Topulca'daki üç hane reisi: Çökelek oğlu Hasan (35), Telli oğlu Mustafa (35), Sofioğlu İbrahim (70). Dördüncü şahıs Durdu oğlu Mustafa ayrı hane kabul edilmedi.

## Nüfus toplamına karşı numaralı şahıs satırı farkı görülen 13 sekme

| Tarihî başlık | Özet nüfus | Numara ile başlayan satır sayısı |
|---|---:|---:|
| BEREKET | 24 | 26 |
| KOC AKAVAK | 49 | 50 |
| CİLME / DEMİR ASLAN | 126 | 136 |
| HACIBEYLÜ | 74 | 75 |
| KARACALU | 23 | 22 |
| KÜÇÜK YAYKIN | 57 | 47 |
| MUSLUCALI | 69 | 70 |
| ORDU | 77 | 78 |
| SEYFELÜ ÜLYA / YUKARI KAVACIK | 45 | 47 |
| YUKARI HACIMASLU / YUKARI ESENLİ | 55 | 40 |
| BÜYÜKLÜ | 104 | 93 |
| DİKENCİK | 41 | 70 |
| KARAOĞLAN | 24 | 25 |

**Büyüklü istisnası:** Kaynakta `104-Çolağın oğlu Ali-30` satırının ardından `*Oğlu Hüseyin-5` yıldızlı şahıs satırı da var. Bu nedenle numarayla başlayan satırların sayısı, tüm şahısları kapsamaz.

**Küçük Yaykın istisnası:** 16 numaralı haneye kadar kayıt yazılmış; 57'ye kadar devam eden şahıs numaraları bulunuyor. Nüfus toplamı ile sıralı kişi satırları birebir eşleşmeden hata kararı verilmez.

## Yeni yayımlanan kaynak parçaları

`catalog/carsamba_1834_topulca_dikencik_ikinci_bolum_20261202.ndjson`

Bu dosya mevcut `kaza-nfs-fihristleri.html` kaynak listesine bağlandı. Haritada tahminî koordinat oluşturulmadı ve mevcut 122 tarihî karye kartı silinmedi.

## Açık denetim

123 sekmenin ham hane/sülale isimlerinin satır satır mevcut site verileriyle birebir eşleşme kontrolü, ayrıca sayfa 2'nin ve fihrist sekmelerinin coğrafî eşleşmesi **tamamlanmadı**. Orijinal NFS varaklarının okunması gerekir. Nüfus başlıklarındaki sayılar bir araya getirilip kaza toplamı olarak ilan edilmemelidir.

## 2 Aralık — Altı köyde hane sıra numarası doğrulaması

Excel'in `Hane N` etiketleri sekme boyunca yeniden `openpyxl` ile tarandı. Aşağıdaki altı köyün her birinde numaralar **1'den son haneye kadar eksiksiz ve tekrarsızdır**; tutarsızlık, üstte yazılı toplam ile etiket dizisi arasındadır. **Bu gözlem özgün Osmanlıca nüfus defterindeki doğru hane sayısını tek başına belirlemez.**

| Köy | Üstte yazılı | Numaralı etiket | Son hane / satır | Son hane reisi |
|---|---:|---:|---|---|
| Akkuzulu | 17 | 18 | 18 / 68 | Topçuoğlu Ali, 5 yaş |
| Cacil (Paşayazı) | 15 | 14 | 14 / 45 | Muslu oğlu Halis, 35 yaş |
| Kuşdoğanlı | 21 | 20 | 20 / 84 | Topal Ömer'in oğlu Muhammet, 36 yaş |
| Küçük Yaykın | 17 | 16 | 16 / 63 | Kara İbrahim, 46 yaş |
| Kürtün | 18 | 19 | 19 / 57 | Osmanoğlu Ali, 55 yaş |
| Namazlu | 19 | 18 | 18 / 82 | Delünün oğlu Hüseyin, 40 yaş |

Altı mevcut köy kartının `excel_hane_sayim_denetimi` alanına kaynak sekmesi, iki sayı, son hane satırı ve hane reisi eklendi; `durumlar` uyarıları da güncellendi. **Hiçbir hane, sülale veya yerleşim kartı oluşturulmadı veya silinmedi.** Yayımlanmış hane sayılarını kaynak belgesinden teyit olmadan değiştirmedik.

- `catalog/carsamba_1834_tercume_122_karye_sulale_parca_1_20261119.ndjson` — 2 kayıt güncellendi.
- `catalog/carsamba_1834_tercume_122_karye_sulale_parca_2_20261119.ndjson` — 4 kayıt güncellendi.
- Dikencik'te ayrı iki bölüme ait hane numaraları **ayrı** tutulmaktadır; aynı hata grubuna alınmaz.
