# BAFRA 1835 — İLK 49 TARİHÎ YERLEŞİM KARŞILAŞTIRMASI

Kaynak: `1835 bafra köyleri nufus sayımı (Otomatik kaydedildi)(1).xlsx` dosyasından çıkarılan, ilk 957 satırlık fihrist/sülale-lakap çalışma verisi.

Karşılaştırılan kaynaklar:
- `catalog/bafra_1834_nfs972_guncel_tekil_koyler_20261120.ndjson` (22 güncel eşleşmeli köy kartı)
- `catalog/bafra_1834_nfs972_tarihi_sulale_dizini_a_t_20261120.ndjson`
- `catalog/bafra_1834_nfs972_tarihi_sulale_dizini_t_z_20261120.ndjson`

## Tespit edilenler

- Kaynakta ilk 957 satır, 49 farklı tarihî yerleşim ifadesi altında derlendi.
- Bunlardan 11'i güncel eşleşmeli 22 köy kartında tarihî ad üzerinden tam eşleşti.
- 20 yerleşim adı, 94 farklı tarihî başlığa sahip NFS.d.972 sülale dizininde tam karakter eşleşmesi sağladı.
- Geriye kalan 29 tarihî başlık bu dizinde birebir bulunmadı; bunlar kesin eksik değildir. Parantezli köy adları, çiftlik ve mahalle adları, imla farklılıkları gözden geçirilmelidir.
- Güncel köy kartlarıyla eşleşen 11 köyün kaynak hanelerine göre 8 hane numarası ilgili kartların hane listesinde yer almıyor. Bu 8 denetimin 4'ü önceki kaynakta (Akalan ve Bengü) kayıtlıydı; 4'ü şimdi eklendi.

## Yeni dört hane denetimi

| Tarihî yerleşim | Hane | Kaynaktaki ham okuma |
|---|---:|---|
| BURUNCA | 4 | Göden Hasan oğlu Mehmed |
| BURUNCA | 7 | Karacoroğlu Osman |
| ÇALKÖY | 13 | Sipahi oğlu Osman |
| ELALAN | 19 | Hüseyin oğlu Hüseyin |

Yeni denetim kaydı: `catalog/bafra_1835_burunca_calkoy_elalan_hane_denetimi_20261202.ndjson`.

## Yorum ve yayın sınırlamaları

1. Buradaki **tam karakter eşleşmesi**, aynı köy adının iki veri dosyasında bulunmasını gösterir; modern coğrafî eşleştirme doğrulaması değildir.
2. 1835 tarihli Excel ve 1834–1844 kapsayan NFS.d.972 dizinlerinin birebir aynı nüfus cetveli olduğu kaynak seviyesinde ispatlanmadı. Bu nedenle hane numarası farkı otomatik düzeltme gerekçesi olamaz.
3. Ayrı olarak tarihî dizinde bulunan aile lakapları, kullanıcıya mükerrer yeni sülale olarak sunulmamalı.
4. Bu kontrol ilk 957 kaynak satırıyla sınırlıdır; Bafra Excel'in tamamı denetlenmiş gibi gösterilmemelidir.

## 2 Aralık 2026 — İkinci ad eşleştirme kontrolü

Önceden tarihî dizin başlığıyla birebir eşleşmeyen 29 kaynaktaki yerleşim ifadesi ayrıca karşılaştırıldı:

- **14 tarihî ad**, yazım farkı veya parantez/mahalle eki giderildiğinde tarihî sülale dizinindeki güçlü aday başlıkla örtüştü; **385 kaynak satırını** kapsar.
- **15 ad**, çoklu aday veya çiftlik/taife/mahalle niteliği nedeniyle belirsiz kaldı; **243 kaynak satırını** kapsar.
- **Bu 29 adın tamamı ayrıca veri denetim dizinine işlendi**: `catalog/bafra_1835_29_tarihi_ad_eslesme_denetimi_20261202.ndjson`.
- Bu sonuçlar modern yerleşim eşleştirmesi veya aynı nüfus sayımı/hane özdeşliği değildir. Yeni köy/sülale kartları açılmadı.

Öne çıkan yazım karşılıkları: Aktekke–AKTEKYE, Çelikalan–ÇELİK ALANI, Dedeli–DEDELÜ, Demşek (Ortadurak)–DEMŞEK, Gazibeyli–GAZİBEYLÜ, İlyaslu–İLYASLI.

Açık denetimler: Ceman Hadis / Cuma Hariz, Çavşur / Çağşur, Gelemağrı / Gelemekari, İlalan / Elalan / İlalanı ve müstakil çiftlik, taife veya mahalle başlıkları.

## Tam Excel yeniden okuması — 2 Aralık 2026 düzeltmesi

Tam kaynak Excel taramasında **1.851 satır / 94 yerleşim başlığı** bulundu.

- İlk 49 başlık: **961 satır**. Önceki 957 sayısı, bir ara okumada 4 Gazibeyli satırının dışarıda kalmasından kaynaklanır.
- Sonraki 45 başlık: **890 satır**.
- Bütün 94 başlığın tarihî NFS.d.972 dizinindeki karşılaştırması: **38 birebir başlık**, **34 güçlü yazım/başlık varyantı**, **22 teyit gerektiren başlık**.
- İlk 49 başlıkta ilk 29 farklı adın **14'ü güçlü başlık eşleşmesi** (389 satır), **15'i açık inceleme** (243 satır). Kalan 20 başlık birebir eşleşir.
- Sonraki 45 başlıkta **18 birebir**, **20 güçlü başlık eşleşmesi** (393 satır), **7 açık inceleme** (106 satır).
- Açık inceleme başlıkları toplam 22 tanedir, 349 kaynak satırını kapsar. Bunlar mutlaka eksik köy değildir: çiftlik, taife, mahalle, kişi grubu veya imla belirsizliği olabilir.

İkinci bölümün satır bazlı ad eşleştirme kaydı: `catalog/bafra_1835_ikinci_45_yerlesim_ad_denetimi_20261202.ndjson`.

**Önemli:** Bu çalışma yalnız **yerleşim başlığı eşleştirmesi**dir. 1.851 hane/lakap kaydının tamamının hane düzeyinde doğrulandığı veya siteye yüklendiği anlamına gelmez. Yeni tarihî eşleştirmeler için mükerrer sülale kartı oluşturulmadı.
