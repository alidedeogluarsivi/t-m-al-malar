# 2 Aralık 2026 — Boyabad ve Eldivan kaynak kalite denetimi

## Boyabad–Saraydüzü, 1837

Kaynak: `1837_BOYABAD_SARAYDUZU_SULALE_LISTESI(2).xlsx`, `SÜLALE LİSTESİ`.

- Site kaynak-satır ayrıntısı dizininde 515 Excel satır numarası yok.
- Bu 515 satırın 261'inde sülale sütunu `SÜLALE ADI BELİRTİLMEMİŞ` olarak yer alıyor.
- 254 satırın sülale sütununda bir ifade var; bunların 207'sinde **akrabalık/ilişki cümlesinden türeyen** etiket tespit edildi (örnek: HASANINOĞULLARI, ALİNİNOĞULLARI, DİĞER KARINDAŞININOĞULLARI). Bu 207 sayısı otomatik dil kuralıyla elde edilen **ön sınıflandırmadır**; teyitsiz sülale sayısı olarak kullanılmaz.
- Geriye kalan 47 satır otomatik incelemede ayırt edilebilir aile lakabı adayıdır; ancak içlerinde `?OĞULLARI`, `ÜVEY BABASI...` ve `RECEBİN OĞLU...` gibi ayrıca yorum gerektirenler bulunur.
- Bunlardan 39 daha belirgin kaynak satırı, köy + sülale adı üzerinden mevcut `catalog/sinop_boyabat_duragan_sarayduzu_sulaleler.ndjson` dosyasıyla karşılaştırıldı. **39/39 köy+sülale eşleşmesi zaten kaynakta vardır.** Yalnız ayrıntılı kaynak-satır dizini eksik olduğundan, ikinci sülale kartı üretilmedi.

## Eldivan, 1845

Kaynak: `ELDİVAN_1845_FİHRİST_SIRALI_TASLAK(8).xlsx`, `ELDİVAN 1845` sekmesi.

- Excel sekmesinde 16 ayrı tarihî yerleşim/mahalle başlığı saptandı.
- Mevcut `catalog/eldivan_1845_okunmus_5koy_sulale_20261118.ndjson` dosyasında 6 kart var; bunlar GÜNEK-AKÇALI, HİSARCIKKAYI, NAHNUZ-AKBULUT, FENE-ELMACI, GÖLESKAYI ve SARAY.
- Açık kontrol başlıkları: DUM(E)LU-ELDİVAN MERKEZ, SEYDİ, ÇİFTLİK, MUTUN-SARITARLA, GEDENE-ÇUKURÖZ, HİSARCIK, ESİRHACIBEG-KÜÇÜK, MEZİDHACIBEG-BÜYÜK, GÖLES, ALVA.
- Birkaç sülale adında bozuk okuma var (ör. `OĞZUOLNLTAURI`, `AKBENK OĞULLARU`); bunlar otomatik standartlaştırılıp doğrulanmış sülale olarak yayımlanamaz.
- Bu 10 başlık site verisinde başka kaynaktan bulunabilir; **yalnız ilgili Eldivan katalog dosyasında görünmüyor**. Nihai eksik oldukları henüz kesinleşmedi.

## Yayın ilkesi

- Kaynak satırının eksik olması, sülalenin yerleşim kartında bulunmadığı anlamına gelmez.
- Aynı köy+sülale adı sitede zaten varsa yeni mükerrer kart açılmamalı.
- Tarihî yerleşim bağımsız doğrulanmadan modern köy adı veya koordinat üretilmemeli.
- Hane, varak, defter ve kaynak Excel satırı ayrı alanlarda korunmalı.
