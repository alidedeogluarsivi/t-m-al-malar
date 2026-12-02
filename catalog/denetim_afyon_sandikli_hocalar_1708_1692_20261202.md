# AFYON / SANDIKLI–HOCALAR 1834 EXCEL KAYNAK DENETİMİ

**Kaynak:** `afyon(1).xlsx`; orijinal Osmanlıca defter görüntüsü bu incelemede kullanılmadı.

## Ayrı tutulması gereken iki defter başlığı

- `sandıklı 1708` adlı Excel sekmesinin **birinci satırında BOA NFS.d.1692** yazıyor: 74 tarihî sıra, eski Excel kaynak katalogunda ayrıca saklı.
- `sandıklı-1834`, `sandıklı-1834 (2)` ve `hocalar` sekme başlıkları **BOA NFS.d.1708** yazıyor. `sandıklı-1834 (2)` sekmesinin sol ve sağ sütun blokları birlikte **68 sıra** içeriyor (sıra 1–68).
- İlk 74 sıralı tabloyu **otomatik olarak NFS.d.1708 diye yeniden adlandırmak yanlış**; farklı başlık/defter numaralarının özgün arşiv görüntüsü ve katalog künyesiyle kontrol edilmesi gerekiyor.
- 74 ve 68 sıralı tablonun **67 satırında varak-sayı eşleşmesi** bulundu; bu, arşiv defterlerinin aynı olduğu anlamına tek başına gelmez. Kısmen farklı köy adları/varaklar mevcuttur.

## Hocalar — iki Excel sekmesinin varak, sayfa, hane ve erkek nüfusu denetimi

`hocalar` sekmesinin **11 numaralı satırı**, `sandıklı-1834 (2)` ile varak, sayfa, hane ve erkek sayısı bakımından **11/11 birebir uyuşuyor**.

| Hocalar fihrist adı | Sandıklı 1708 fihristindeki yazım | Varak | Sayfa | Hane | Erkek |
|---|---|---:|---:|---:|---:|
| TAVIL-DAVULGA | TAVIL | 111 | 92 | 18 | 48 |
| ÖRTÜLÜ | URTULU/ÖRTÜLÜ | 137 | 119 | 4 | 20 |
| AVGANCIK | OĞLANCIK | 152 | 134 | 38 | 121 |
| AKÇADERE-AKÇABADIRIK | AKÇADERE-AKÇABADIRIK | 158 | 138 | 33 | 118 |
| ÇALICA-ÇALCA | ÇALICA | 161 | 142 | 29 | 110 |
| AHIRHİSARI | AHARHİSARI | 165 | 145 | 36 | 117 |
| DEVLETHAN | DÜLHAN | 169 | 149 | 46 | 157 |
| ÇEBNİ | ÇEBNİ | 173 | 154 | 57 | 240 |
| ULU | ULU | 204 | 182 | 6 | 22 |
| YAĞCI(LAR) | BAĞCILAR veya YAĞCILAR | 205 | 183 | 4 | 14 |
| HOCALAR | HOCALAR | 265 | 213 | 60 | 211 |

**Toplam hesabı: 331 hane, 1.178 erkek.** `hocalar` sekmesinin sonunda `TOPLAM 313 hane / 1.130 erkek` yazıyor. **18 hane ve 48 erkek farkı, ilk satır Tavıl/Davulga'ya eşittir.** Tablo toplamının Tavıl/Davulga'yı dışarıda bıraktığı düşünülebilir; bunun bir kaynak satırı hatası mı yoksa idari kapsam ayrımı mı olduğu **teyitsiz**.

Sekme sonundaki `GÜRE, İHSANİYE, KOCAGÖL, VİRANCIK, KOZLUCA` adları `1834 yılı defterlerinde tespit edilemedi` başlığı altında yazıyor. **Bu beş ad 11 kayda veya sayısal toplam hesaplarına katılmadı.**

## Envanter işlemi

`catalog/afyon_hocalar_sandikli_1834_nfs1708_11_cift_sekme_20261202.ndjson` dosyasına 11 kaynak satırı; varak, sayfa, hane, erkek, iki sekmedeki ad varyantı ve kaynağın tam kimliği aktarıldı. `kaza-nfs-fihristleri.html` sayfasına **tarihî kaynak fihristi** olarak bağlandı.

- Modern köy adı/ilçe koordinatı kesinleştirilmedi.
- Aşiret başlıklarından yeni sülale üretilmedi.
- `sandikli_1834_74_ham_excel_fihrist_1692_1708_denetim_20261202.ndjson` kaydı diğer kaynak başlığından ayrı korundu.
- Kaynak sayı uyuşmazlığı otomatik olarak düzeltilmedi.

**Açık iş:** Diğer 57 Sandıklı 1708 satırının mevcut site kartlarıyla tekil karşılaştırılması; 1692/1708 defter numarası farklılığının özgün BOA defter görüntüleri üzerinden kontrolü.

## Tamamlanan ek kontrol — NFS.d.1708 fihristinin diğer 57 sırası

`afyon(1).xlsx` / `sandıklı-1834 (2)` sekmesinde iki yan sütun bloğu birlikte okundu: 1–68 sıra **tam ve tekrarsız**. `hocalar` sekmesindeki 11 kayıt aynı **varak/sayfa/hane/erkek** anahtarıyla ayrıldı (sıra 15, 33, 38, 40, 41, 42, 44, 45, 52, 53, 68). Kalan **57 sıra**, `catalog/sandikli_1834_nfs1708_57_kalan_fihrist_karsilastirma_20261202.ndjson` dosyasına kaydedildi.

- **12 sıra** mevcut `catalog/kaza_yerlesim_eslesmeleri_20261127.ndjson` kataloğundaki Sandıklı NFS.d.1708 kartlarıyla **yerleşim adı + varsa hane + varsa erkek** alanları üzerinden örtüşüyor: Kuyucak, Dutağacı, Bektaş, Dodurga, Yayman, Susuz, Kızılca, Saltık, Sorkun, Yavaşlar, Kargın ve Selçik. Bazılarında mevcut karttaki hane/erkek alanı boş olabilir; bu durumda eşleşme **aynı isimli kaynak kaydıyla** sınırlıdır, tam sayısal doğrulama değildir.
- **45 sıra** adı geçen **seçili katalogda** aynı anahtarla eşleşmedi. Bu, tüm GitHub/site verilerinde bulunmadığı veya yeni bir modern köy olduğu anlamına gelmez.
- 57 sıranın **5'i mahalle** (Aca, Çay, Cumaher, Hisar, Çakır), **3'ü aşiret** (Akdağ ?, Akdağ Horzum, Özbekli), **1'i iskân/gelme açıklaması** (Altundaş ve Sandıklı'dan gelenler). Dolayısıyla yalnız **48 sıra**, ilk elemede tarihî yerleşim başlığı olarak tasnif edildi. Bu 48'in bağımsız karye olduğu yine orijinal defterden teyit gerektirir.
- İlk 11 Hocalar kaydı + diğer 57 kayıt = **68 fihrist sırası**. İlk 74 sıralı ve kendi başlığında **NFS.d.1692** yazan `sandıklı 1708` sekmesi **bunlardan ayrı tutuluyor**.
- Kaynak fihristinin 57 yeni satırında Excel'deki **varak, sayfa, hane, erkek, sıra ve özgün yer adı** korunur. Güncel köy adı, koordinat, sülale ve kaynak satırından görülmeyen hane reisi uydurulmadı.

İki farklı kaynak kataloğu, `kaza-nfs-fihristleri.html` içindeki **aynı NFS fihristi** sayfasına bağlandı. Canlı site önbelleği ve harita yayını ayrıca doğrulanmalıdır.
