# Çarşamba 1834 — BOA NFS.d.975 sülale kanıt türü denetimi

**Kaynak:** `çarşamba 1834 (Otomatik kaydedildi)(1).xlsx`; sitedeki `catalog/carsamba_1834_tercume_122_karye_sulale_parca_{1,2,3}_20261119.ndjson` kayıtları.

## İnceleme

- **122 tarihî yerleşim/kaynak başlığı** ve **1.901 numaralı hane** incelendi.
- Mevcut `okuma_turu` alanına göre **1.472 hane açık `EXPLICIT_OGLU`**, **309 hane `LAKAP_DERIVED`**, **120 hane `AMBIGUOUS`** sınıfında.
- Önceki sülale dizininde tarihî yerleşim başlığıyla birlikte **1.503 ad** sayılıyordu. Bu, tekil kişi veya hane sayısı değildir.
- **1.220 yerleşim–ad ilişkisi** için aynı tarihî yerleşim kaydında en az bir `EXPLICIT_OGLU` hanesi bulunuyor. Bunlardan **10 ilişkide** ayrıca `LAKAP_DERIVED` haneler de bulunuyor.
- **283 yerleşim–ad ilişkisi** yalnız `LAKAP_DERIVED` hanelerden türetilmiş. Bunlar daha önce sülale dizininde yer alıyordu, ancak **Osmanlıca metinde `oğlu` biçimiyle doğrulanmış değildir**; `sulale_lakap_adaylari` alanına taşındı.
- **120 belirsiz hanede** `sulale` alanı bulunmuyordu; ham `asli_lakap` ifadeleri korundu.
- **Hiçbir hane, kişi, özgün lakap veya sülale adayı silinmedi**. Hane içindeki `sulale` alanının eski türetme değeri ayrıca korundu, `sulale_aday` ve `sulale_kanit_durumu` açıklandı; tarihî yerleşim düzeyindeki `sulaleler` dizini yalnız aynı yerleşimde açık-oğlu işareti taşıyan adlara indirildi.

## Sülale fihristi görünümü

`kaza-nfs-fihristleri.html` artık aşağıdaki bölümleri ayrı gösterir:

1. **SÜLALE:** `sulaleler` dizinindeki, en az bir açık-oğlu hane işaretiyle desteklenen adlar.
2. **LAKAPTAN TÜRETİLEN SÜLALE ADAYLARI (KESİN DEĞİL):** `sulale_lakap_adaylari`; bunlar aranabilir, fakat doğrulanmış sülale diye sayılmaz.
3. **HANE DİZİNİ:** ham `asli_lakap` yazımı; aday hanelerde `LAKAP ADAYI` işareti.

## Dikkat

Bu işlem **mevcut Excel çevirisi içinde kayıt kanıtının otomatik sınıflandırılmasıdır**, asıl Osmanlıca nüfus defterinin yeniden okunması değildir. `EXPLICIT_OGLU` etiketi başka bir çeviriden aktarılmış olabileceği için tek başına nihai arşiv doğrulaması anlamına gelmez. `LAKAP_DERIVED` sınıfında da bozuk ayrılmış `o ğlu` gibi ifadeler bulunabilir; Osmanlıca görüntüler üzerinden bunlar tek tek kontrol edilmeli.

Sülale sözlüğü ve harita için **yalnız `sulaleler` alanının yayınlanması**, `sulale_lakap_adaylari` adlarının ise denetim notlarıyla kaynak fihristinde korunması gerekir. Modern konum uydurulmadı, ayrı il/ilçe/köy menüsü açılmadı.

### İşlenen kaynaklar

- `catalog/carsamba_1834_tercume_122_karye_sulale_parca_1_20261119.ndjson` — 42 başlık
- `catalog/carsamba_1834_tercume_122_karye_sulale_parca_2_20261119.ndjson` — 42 başlık
- `catalog/carsamba_1834_tercume_122_karye_sulale_parca_3_20261119.ndjson` — 38 başlık
