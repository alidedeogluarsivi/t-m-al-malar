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
