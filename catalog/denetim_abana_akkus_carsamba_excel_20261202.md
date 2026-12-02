# 2 Aralık 2026 — Abana, Akkuş/Tuzak ve Çarşamba Excel kaynak karşılaştırması

## Kastamonu / Ginolu, Zaviye Divanı — BOA NFS.d.890 (1840)

Kaynak: `ABANA(1).xlsx`, `Sayfa1` ve `Sayfa1 (2)` sekmeleri.

İki sekme aynı hane/sülale satırlarını **köy sırası** ve **alfabetik sülale sırası** olarak tekrar ediyor. İkisini birleştirip 500+ ayrı hane saymak hatalıdır.

- **6 tarihî başlık**: ABANA, SINARCIK, BAHCE, KELMAS, PAZAR YERİ, SAYRADA.
- **252 sayısal hane/sülale satırı** (bir satırdaki `sayfa atlanmış` notu hane veya sülale sayılmadı).
- **127 farklı tarihî yerleşim + ham ad/lakap ifadesi ilişkisi**. Bunların 121'i `OĞULLARI` ile biten yazılış, kalan 6'sı belirsiz veya `OĞULLARI` biçimi dışında ifadeler içeriyor.
- Güncel yerleşim eşleştirmeleri ve varaklar özgün defterle teyit edilmeden kesinleştirilmedi.
- Ana katalog: `catalog/ginolu_zaviye_1840_nfs890_alti_tarihi_koy_sulale_20261202.ndjson`; mevcut NFS fihrist sayfasına bağlandı.
- **Dikkat:** GitHub kaynak fihristi 6 tarihî köyün sülale adlarını ve köy düzeyinde hane-satır sayılarını içerir. Tam 252 satırın hane numarası eşleşmelerini içeren detaylı yerel çıkarım, site kataloğuna henüz aktarılmış değildir. Bu iki düzey birbirine karıştırılmamalıdır.

### Yerleşimlere göre kaynak satırları

| Tarihî başlık | Sayısal hane/sülale satırı |
|---|---:|
| ABANA | 63 |
| SINARCIK | 49 |
| BAHCE | 40 |
| KELMAS | 41 |
| PAZAR YERİ | 34 |
| SAYRADA | 25 |
| **Toplam** | **252** |

## Ordu / Karakuş (Akkuş), Tuzak Köyü — NFS.d.2351 (1840)

Kaynak: `AKKUŞ-TUZAK 1840 EXCEL(1).xlsx`, `tuzak-akkuş-1840` sekmesi, 128. satırda defter künyesi **2351**.

- **28 numaralı hane**, 17 farklı **dolu sülale hücresi** değeri.
- 2, 4, 17 ve 25 numaralı hanelerin sülale hücreleri boş, **önceki hanenin sülalesi olarak otomatik doldurulmadı**.
- **Excel 65. satır:** MOLLA OĞULLARI, AHMED b. HALİL, **32 yaş**, Miladî doğum **1838** yazıyor; 1840−32 = **1808** olur. Asıl defterden teyit bekliyor.
- **Excel 91. satır:** DELİCE OĞULLARI, HÜSEYİN b. HASAN, **17 yaş**, doğum sütununda **182** yazıyor; rakam eksik. 1840−17 = 1823 olabilir, **teyitsiz**.
- Hane anahtarlı katalog: `catalog/akkus_tuzak_1840_nfs2351_28_hane_sulale_excel_20261202.ndjson`, mevcut fihriste bağlandı.

## Samsun / Çarşamba 1834

Kaynak: `çarşamba 1834 (Otomatik kaydedildi)(1).xlsx` **128 sekme**. İlk 25 köy sekmesinde köy başlığı, `YEKÜN` satırı, hane ve kişi okumasının yan yana geçtiği doğrulandı. Kaynak `BOA NFS.d.975` ve ilgili Çarşamba kataloglarıyla satır eşleştirmesi henüz tamamlanmadı. Sayfada yazan `Hane` ve `Nüfus` sayıları, sırayla karşılık gelen şahıs satırlarının sayısıyla ayrıca karşılaştırılmalıdır.

## Esas

Veri kaynağı olarak Excel okunur; özgün NFS varak/fotoğraf teyidi olmayan ad okuması kesin karar sayılmaz. Sülale olmayan lakap ve açıklama zorla `OĞULLARI` yapılmaz. Yeni güncel köy koordinatı oluşturulmaz ve mevcut site kartı silinmez.
