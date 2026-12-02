# 2 Aralık 2026 — TÜM ERİŞİLEBİLİR EXCEL DOSYALARI / KAYNAK ENVANTER DENETİMİ

## Kapsam ve metodoloji

- Yerel çalışma ortamında erişilebilen **23 .xlsx dosyası** tam tarandı.
- **531 çalışma sayfası** ve **104.418 boş olmayan çalışma sayfası satırı** okundu.
- `openpyxl` salt-okunur modda, her sekmede `reset_dimensions()` uygulanarak, tanımlı yazıcı alanı/range sınırı kullanılmadan tarama yapıldı.
- 23 dosyada okuma hatası çıkmadı. Sayılar **hane, şahıs, sülale, tekil köy veya yüklenmiş site kaydı sayısı değildir.** Aynı bilgi farklı sayfalarda ve Excel sürümlerinde tekrar edebilir.
- Buradaki kapsam, bu oturumda diske erişilebilen 23 Excel'dir. Önceki diğer sohbetlerde kullanılmış fakat çalışma ortamında bulunmayan dosyalar için **tam tarandı** iddiası kurulmaz.

## Dosya listesi ve kaynak amacı

| Dosya | Sekme | Dolu satır | İnceleme notu |
|---|---:|---:|---|
| 1 NOLU TERCÜME TASLAĞI(3).xlsx | 2 | 261 | Çeltikçi iki tercüme sayfası |
| 1835 bafra köyleri nufus sayımı (Otomatik kaydedildi)(1).xlsx | 117 | 12.645 | Bafra ilk sürüm; 94 tarihî başlık karşılaştırıldı |
| 1835 bafra köyleri nufus sayımı(2).xlsx | 124 | 15.335 | Bafra ikinci sürüm; 7. hane Tekye kaydı işlendi |
| 1837_BOYABAD_SARAYDUZU_SULALE_LISTESI(2).xlsx | 2 | 4.797 | Boyabad/Saraydüzü sülale listesi; 515 kaynak satırı denetimi mevcut |
| 6 NOLU E-SATIŞ(2).xlsx | 3 | 138 | Simav Çavdır NFS.d.1629 tercüme |
| 8 NOLU(2).xlsx | 2 | 226 | Aşağıyağcılar tercüme çalışması |
| ABANA(1).xlsx | 2 | 778 | Kastamonu Abana/Bozkurt yerleşim ve sülale fihristi |
| ACIKLI KÖYÜ(1).xlsx | 4 | 139 | Acıklı köyü 1834–1844 tercüme ve kaynak listesi |
| ADANA(2).xlsx | 1 | 38 | Cebel-i Kozan 1851 NFS fihristi; mevcut katalogla sayı farkları denetlenecek |
| AKKUŞ-TUZAK 1840 EXCEL(1).xlsx | 1 | 97 | Akkuş Tuzak 1840 köy tercümesi |
| ALAÇAM defter analız(2).xlsx | 15 | 15.211 | Alaçam kişi, yaş, köy ve istatistik fihristleri |
| ARIM(1).xlsx | 4 | 2.290 | Çarşamba Arım ve çevresi nüfus ve coğrafî kaynaklar |
| AĞCASU(1).xlsx | 1 | 62 | Ağcasu sülale ve hane listesi |
| BOYABAD KAZASI SÜLALELER(2).xlsx | 2 | 10.761 | Boyabad 1837 NFS.d.852 ve Saraydüzü kaynakları |
| ELDİVAN_1845_FİHRİST_SIRALI_TASLAK(8).xlsx | 2 | 1.965 | Eldivan 1845 sıralı hane/sülale fihristi |
| afyon(1).xlsx | 26 | 1.792 | Afyon Sandıklı, Bolvadin, Çay ve Sincanlı NFS başlıkları; bazı defter no/sekme adı farklı |
| aileler-cemaatler alaçam(1).xlsx | 11 | 16.742 | Alaçam aile lakabı, modern soyadı açıklaması ve köy listeleri; ham lakap otomatik sülale değildir |
| ankara(2).xlsx | 31 | 1.692 | Ankara Çubuk, Bâlâ, Haymana, Nallıhan ve diğer kaza fihristleri |
| artvin(1).xlsx | 7 | 279 | Ardanuç 1835 NFS.d.2761; DEFTER sekmesinin 48 başlığı kaynak-fihriste eklendi |
| arşiv(1).xlsx | 40 | 12.031 | Çeşitli bölgeler ve Osmanlı defter künyeleri; karışık envanter |
| ÇORUM KARGI 1840(1).xlsx | 1 | 242 | Kargı 1840 NFS.d.1865, mevcut 236 hane ve sülale çalışmasıyla ilişkilendirildi |
| çarşamba 1834 (Otomatik kaydedildi)(1).xlsx | 128 | 6.497 | Çarşamba 1834 çok sekmeli köy ve sülale çalışması |
| çıldır (Otomatik kaydedildi)(1).xlsx | 5 | 400 | Çıldır-Posof-Mirhev 1835 NFS.d.2762/2774 fihristleri |
| **TOPLAM** | **531** | **104.418** | **23 Excel** |

## Doğrulanan ve mevcut siteyle ilişkilendirilen başlıca işler

- **Bafra:** iki Excel sürümü karşılaştırıldı. 94 tekil tarihî NFS.d.972 karye başlığı, 1.468 tarihî karye-sülale adı ilişkisi (hane/şahıs toplamı değil), ayrıca kaynak türü ve NFS.d.990 denetimi.
- **Alaçam:** 52 güncel kart, 40 tarihî başlık altında; 745 tarihî başlık-sülale ilişkisi. Ham lakap ile doğrulanmış sülale ayrı tutuldu.
- **Boyabad/Saraydüzü:** mevcut `catalog/denetim_20261202_boyabad_eldivan.md` dosyasındaki 515 kaynak satırı farkı ve sülale adı okuma riskleri incelenmiş; yeniden mükerrer kart açılmamalı.
- **Eldivan:** mevcut köy/hane/sülale fihristleri ve 16 tarihî yerleşim/mahalle başlığına ait kontrol notları korunuyor.
- **Çorum/Kargı:** NFS.d.1865 236 hane dizini önceden siteye bağlanmış.
- **Çıldır, Posof, Mirhev:** mevcut NFS.d.2762/2774 tarihî fihristleri korunuyor.
- **Artvin/Ardanuç:** `artvin(1).xlsx` / `DEFTER` sekmesindeki **48 tarihî başlık**, `catalog/ardanuc_1835_nfs2761_48_excel_ham_fihrist_20261202.ndjson` olarak **kaynak türünde kaydedildi ve mevcut NFS fihristi sayfasına bağlandı**. Güncel parantezli adlar ve soru işaretli okumalar teyitsizdir.

## Henüz kesinleştirilmemiş bölümler

1. **Afyon/Sandıklı:** `sandıklı 1708` sekmesinin ilk satırında `NFS 1692` yazıyor; defter numaraları ve sayfa/varak değerleri doğrudan tek deftere bağlanmadan evvel doğrulanmalı.
2. **Ankara:** Çubuk, Bâlâ, Haymana, Nallıhan çok sayıda başlık; mevcut siteyle tek tek defter/varak/kaza kontrolü gerekiyor.
3. **Artvin:** 48 kayıt kaynak düzeyinde işlendi; modern ilçe/köy eşleştirmesi ve koordinat doğrulaması yok.
4. **Çarşamba / Arım / Boyabad:** hane ve lakap dizinlerinin mevcut siteye birebir satır düzeyinde fark kontrolü tamamlanmadı.
5. **Abana, Tuzak, Ağcasu, Açıklı, Çeltikçi, Aşağıyağcılar, Simav/Çavdır:** belge ve sülale içeriğinin satır düzeyinde son fihrist kontrolü devam ediyor.
6. **arşiv(1).xlsx:** çok bölgeli kaynak defter künyelerinin, benzer isimli yerleşimleri ve aynı defterin tekrarlarını ayıran denetimi tamamlanmadı.

## Koruma ilkesi

- Eski kaydı silme, kaynak görünümü olmadan hane/varak numarası uydurma, parantez içindeki güncel köyü kesin eşleştirme veya yalnız lakaptan yeni `OĞULLARI` sülalesi üretme.
- Kaynak-only tarihî kayıtlar **haritada koordinat uydurularak** nokta yapılmaz.
- Siteye yüklenen GitHub kaynakları ile canlı tarayıcıda fiilen görünen sonuçlar farklı denetimlerdir; canlı dağıtım bu raporda doğrulanmadı.

## Ek işleme — Sandıklı 1834 ham fihristi

`afyon(1).xlsx` / `sandıklı 1708` sekmesinde **74 sıra numaralı başlık** bulundu. Kaynak satırı `1834 Sandıklı NFS 1692` dese de sekme adı `1708` olduğundan arşiv numarasını kesinleştirmeden işaretledik.

`catalog/sandikli_1834_74_ham_excel_fihrist_1692_1708_denetim_20261202.ndjson`: 74 ham başlık, kaynak sayfa/numara sütunu ve Excel satırları korunmuştur; aşiret kayıtları yeni köy gibi sayılmamış, soru işaretli Osmanlıca okumalar düzeltilmemiştir. Mevcut tek NFS fihristine **künyesi teyitsiz ham kaynak** olarak bağlanmıştır. Güncel köy eşleşmesi, hane/erkek sayısı, harita koordinatı ve sülale adları bu kaynak için uydurulmadı.

## 2 Aralık — Artvin ve Ankara kaynak-satır eşleştirme devamı

### Ardanuç — NFS.d.2761

`artvin(1).xlsx`: `DEFTER` (48 tarihî fihrist sırası) ile `ESKİYENİ` (49 eski–yeni ad çifti) sekmeleri karşılaştırıldı.

- 45 fihrist sırasında eski/yeni ad için Excel içi karşılık **adayı** bulundu.
- 3 okuma açık kaldı: **SIBAHA/SAYNAHA?**, **NUÇ TALUR DERUNAN?**, **UNGATHU?**.
- **ANÇLU → ANÇGORA → ANAÇLI** güçlü fakat Osmanlıca asıl okuma bekleyen adaydır.
- `catalog/ardanuc_1835_nfs2761_48_excel_ham_fihrist_20261202.ndjson` dosyasındaki 45 satıra `eskiyeni_guncel_ad_adayi` notu eklendi; `eslesme_kesin:false` korundu.
- Kaynak raporu: `catalog/ardanuc_1835_nfs2761_eskiyeni_eslesme_denetimi_20261202.md`.

### Ankara / Bâlâ — NFS.d.1768

`ankara(2).xlsx` / `BALANAHİYE-1840` sekmesinin kendi belge başlığı **1842, BOA NFS.d.1768** olarak geçmektedir. Tüm **49 tarihî kayıt**, sayfa + ad + hane + erkek nüfus ölçütleriyle sitedeki `catalog/ankara_nfs_eslesmeleri.ndjson` ve `catalog/ankara_hasanoglan_tarihi_nfs_20261126.ndjson` ile karşılaştırıldı.

- Mevcut kataloglarda **16 satır birebir** bulunuyor; bunlardan biri Hasanoğlan.
- **33 satır** tam kaynak anahtarına göre bulunmadı. Bunların başka adla/defterle/kaynak dizininde mevcut olmadıkları henüz kanıtlanmadı.
- Kaynak-satır eksikleri `catalog/bala_1842_nfs1768_33_excel_kaynak_farki_20261202.ndjson` dosyasına işlendi ve **mevcut NFS fihrist ekranına** bağlandı.
- Örnek: Üreğil (s.3, 8 hane, 30 erkek), Kayaş (s.3, 13 hane, 30 erkek), Solfasol (s.6, 34 hane, 94 erkek).
- Tarihî defter künyesi korunarak yanlış güncel köy/harita koordinatı eşleştirmesi yapılmadı.

Bu toplamlar önceki 23 Excel teknik tarama kapsamına **ek dosya** olarak sayılmamalıdır; aynı 23 dosyanın satır düzeyindeki yeni analizleridir.

## Çarşamba 1834 — 128 Excel sekmesi derin denetimi

`çarşamba 1834 (Otomatik kaydedildi)(1).xlsx` kaynak dosyasının **128 sekmesi** yeniden satır satır tarandı: 123 sekmede hane toplamı, 119 sekmede nüfus toplamı başlığı okundu. Özetlerde görünen sayılar kaynak bölümleri ve olası tekrarlar ayrıştırılmadan Çarşamba'nın kesin nüfusu kabul edilemez.

- **7 sekmede** yazılı hane ile gözlenen en büyük hane numarası arasında fark görüldü; Dikencik dosyasında iki ayrı bölümü bulunduğundan iki toplamın karıştığı anlaşıldı.
- **13 sekmede** numaralı şahıs satır sayısı ile yazılı nüfus başlığı uyuşmuyor; bazı satırlar yıldız veya ek notlarla yazıldığından bunlar kesin yanlış nüfus olarak işaretlenmedi.
- Yukarı Kavacık'ın **Topulca Mahallesi**: 3 hane, 9 erkek (ayrı alt yerleşim kaynak bölümü).
- Dikencik ikinci Excel kaynak bölümü: 13 hane, 29 erkek; ilk Dikencik bölümü 11 hane, 41 erkek ve sitede zaten var.
- İki kaynak bölümü `catalog/carsamba_1834_topulca_dikencik_ikinci_bolum_20261202.ndjson` olarak **mevcut tek fihriste** bağlandı; güncel köy/koordinat uydurulmadı.
- Ayrıntılı rapor: `catalog/denetim_carsamba_1834_128_sekme_hane_nufus_20261202.md`.

## Çarşamba 1834 — 122 yerleşimde sülale/lakap kaynak ayrımı

Üç Çarşamba NFS.d.975 katalogunda **122 tarihî başlık, 1.901 hane** denetlendi:

- **1.472** hane açık `oğlu` sınıfında, **309** hane lakaptan türetilen sınıfta, **120** hane belirsiz sınıfta.
- **1.503** eski köy–sülale adının **1.220'si** aynı yerleşimde en az bir `EXPLICIT_OGLU` hane ile destekleniyor.
- Yalnız lakap türetmesine dayanan **283** ilişki `sulale_lakap_adaylari` alanına taşındı. Kaynak hane kayıtları ve ham lakaplar korunuyor.
- NFS fihristinde kesinlik iddiası olmayan sülale adayları ayrı gösteriliyor ve aranabiliyor.
- Detay raporu: `catalog/denetim_carsamba_1834_128_sekme_sulale_kanit_20261202.md`.

## Afyon / Sandıklı–Hocalar: NFS 1692/1708 iki Excel sekmesi kontrolü

- `afyon(1).xlsx` içinde **74 kaynak başlıklı `sandıklı 1708` sekmesi kendi ilk satırında 1692 numaralı defteri** gösteriyor; `sandıklı-1834 (2)` ve `hocalar` sekmeleri ise **1708** gösteriyor. İki kaynak başlığının aynı arşiv defteri olduğu henüz doğrulanmadı.
- `sandıklı-1834 (2)` başlıklı iki sütunlu fihristte **68 tarihî sıra**, `hocalar` sayfasında **11 sıra** kontrol edildi. Hocalar'daki 11 satır **varak + sayfa + hane + erkek** değerleriyle 68 sıralı fihriste birebir uyuyor.
- Hocalar sayfasının 11 satır toplamı **331 hane, 1.178 erkek**; en alttaki `TOPLAM` satırı **313 hane / 1.130 erkek**. Fark **18 hane / 48 erkek** = Tavıl/Davulga satırı; neden kesinleşmedi.
- 11 tarihî kaynak kayıtları `catalog/afyon_hocalar_sandikli_1834_nfs1708_11_cift_sekme_20261202.ndjson` içinde korundu ve mevcut NFS fihristine bağlandı. Güncel köy koordinatı eklenmedi.
- Ayrıntılı rapor: `catalog/denetim_afyon_sandikli_hocalar_1708_1692_20261202.md`.

## Afyon / Sandıklı NFS.d.1708 — 68 sıra kaynak-fihrist kontrolü tamamlandı

`afyon(1).xlsx` / `sandıklı-1834 (2)` iki sütun bloğunun **68 sırası** işlendi. `hocalar` sekmesinde aynı varak/sayfa/hane/erkek bilgileriyle bulunan **11 sıra**, önceki katalogda yer alıyordu; **diğer 57 sıra** `catalog/sandikli_1834_nfs1708_57_kalan_fihrist_karsilastirma_20261202.ndjson` dosyasına eklendi.

- **12/57** sıra mevcut Sandıklı NFS.d.1708 kaza-eşleşme katalogundaki aynı yerleşim adı ve mevcut sayısal alanlarla karşılık buldu.
- **45/57** sıra bu **seçili** katalogla birebir karşılaşmadı; başka arşiv dosyalarında bulunmadığı kanıtlanmaz.
- 57 satırın **9'u köy değildir** (5 mahalle, 3 aşiret, 1 iskân/gelme açıklaması).
- İlk 74 satırlık `sandıklı 1708` sekmesinin başlığı **NFS.d.1692**, 68 sıralı `sandıklı-1834 (2)` başlığı **NFS.d.1708** yazdığı için bu iki belge numarası kesinleşmeden birleştirilmedi.
- **68 sıra = önceki 11 + yeni kaynak 57**; çift sayılmış 11 Hocalar satırı yeni kaynak dosyasına yeniden alınmadı.
- İki kaynak dosyası mevcut tek NFS fihristine bağlandı; modern koordinat, yeni sülale veya ikinci köy kartı üretilmedi.

Ayrıntılı çapraz rapor: `catalog/denetim_afyon_sandikli_hocalar_1708_1692_20261202.md`.

## Ağçasu ve Acıklı — 2 küçük Excel'in yeni kaynak denetimi

- **`AĞCASU(1).xlsx` / Ağçasu 1845 (Excel başlığı NFS.d.2079):** 15 hane, **44 erkek sıra**, **11 yazılı sülale**. Sitedeki 1845 Akçasu sülale kartında **İMAM OĞULLARI** eksikti; 11. hane / 34. sıra / Sancak Mustafa b. Mehmed (1818) kaynak satırıyla eklendi; 1840 ayrı kaydı korunuyor. Hane 14'te baba adı boş. 44 erkek için 2 yaş–doğum yılı uyuşmazlığı var.
- Yeni kaynak: `catalog/agcasu_1845_nfs2079_15_hane_44_erkek_20261202.ndjson`, mevcut NFS fihristine bağlandı.
- **`ACIKLI KÖYÜ(1).xlsx` / Acıklı 1834–1844:** 83 kaynak satırının 32'sinde doğum yılı 1834 sonrası. Çarşamba Acıklu NFS.d.975 ilk sayım kaydındaki **18 hane / 50 erkek** sayılarına bu takip kayıtları eklenerek sahte 83 erkek toplamı üretilmedi. Var olan köy kartına `ek_excel_kaynak_denetimi` bilgisi kondu.
- Detay raporu: `catalog/denetim_agcasu_acikli_excel_20261202.md`.

## Çeltikçi 1839 ve Kargı 1840 — yeni ayrıntılı hane kontrolü

- **`1 NOLU TERCÜME TASLAĞI(3).xlsx` / Kirmasti Çeltikçi, NFS.d.1462 (1839):** 39 hane ve sıra 1–82 eksiksiz. 36 farklı ham sülale/lakap yazımından 28'i açık `OĞULLARI` biçiminde, 8'i farklı unvan/lakap türündedir. 4 ek tevellüd (1839/1842) ilk sayım sırasına yeniden eklenmedi. İki yaş/yıl uyuşmazlığı, iki Hicrî yıl/eksik Miladî alanı tespit edildi. Kaynak: `catalog/kirmasti_celtikci_1839_nfs1462_39_hane_82_erkek_20261202.ndjson`; tek NFS fihristine bağlandı. Aynı Excel'deki **Çankırı Fene 1836 NFS.d.1834** kaydıyla birleştirilmedi.
- **`ÇORUM KARGI 1840(1).xlsx` / Kargı NFS.d.1865:** mevcut katalogdaki 3 tarihî mahallenin **236 hane** kaydı yeniden tek tek doğrulandı. İmambeğ 92/226, Mihrîhatun 92/212, Orta 52/144; **236 hane, 582 erkek**. Katalogdaki boş hane/erkek özet alanları ve denetim notları tamamlandı; aynı 236 hane yeniden yüklenmedi. `catalog/kargi_1840_nfs1865_236_hane_sulale_20261202.ndjson` tek NFS fihristine bağlandı.
- Ayrıntılı rapor: `catalog/denetim_celtikci_kargi_excel_20261202.md`.

## 3 Aralık — Fene/Nahnuz 1836 ve Aşağıyağcılar 1841 kaynak karşılaştırması

- `1 NOLU TERCÜME TASLAĞI(3).xlsx` ilk sekme: Fene/Çankırı **1836, NFS.d.1834 (Excel başlığı)** — **22 hane / 16 ham ad**, 14 yazılı `OĞULLARI` ve iki lakap; **yalnız 18–22. hanelere ait 49–61 sıralı 13 şahıs** ayrıntılı tercüme edilmiş. Ayrı Nahnuz **3 hane**, Oruç ve Kazak Oğulları. 1845 Eldivan Fene/Nahnuz NFS.d.1843 kayıtlarıyla birleştirilmedi.
- Kaynak: `catalog/fene_nahnuz_1836_nfs1834_excel_kismi_tercume_20261203.ndjson`.
- `8 NOLU(2).xlsx` Balat/Dursunbey Aşağıyağcılar **1841, NFS.d.1459 (Excel başlığı)**: aynı içeriği tekrar eden iki sekme; yalnız **38 hane, 103 erkek** sayıldı. 23 ham adın 22'si açık `OĞULLARI`, `İMAM HANESİ` ayrı tutuldu. **37. hane baba adı boş**, 61. sıranın Miladî doğum alanı **18411** yazıyor. Kaynak: `catalog/asagi_yagcilar_1841_nfs1459_38_hane_103_erkek_20261203.ndjson`.
- Her ikisi tek NFS fihristine bağlandı. Ayrıntılı rapor: `catalog/denetim_fene_nahnuz_asagi_yagcilar_20261203.md`.

## 3 Aralık — Adana Cebel-i Kozan 1851 NFS 3712–3715 71 kaydın mükerrerlik ve tür denetimi

- `ADANA(2).xlsx` fihristinde **71 tekil kayıt**, dört ayrı BOA NFS defter başlığı (`3712` 35, `3713` 4, `3714` 19, `3715` 13) vardır.
- Excel kaynak fihristindeki 1–71 sıra numarası **iki yan sütun bloğunda** yazılıydı; mevcut katalog satırları ise dönüşümlü düzende bulunduğundan kimlik numaraları kaynak sırası olarak yorumlanmamalıdır. Mevcut `catalog/cebelikozan_1851_nfs3712_3715_71_fihrist_20261202.ndjson` dosyasındaki 71 kartın tamamına **özgün sıra, Excel satırı, kaynak bloku ve başlık türü** eklendi; yeniden 71 kayıt açılmadı.
- Kaynak türü: **56 aşiret, 8 tarihî yerleşim adayı, 6 mevki/alt bölüm ve 1 adı eksik** (59. sıra).
- 71 satırın sayısal özetleri **723 hane, 1.347 erkek**; farklı kaynak türleri olduğu için 71 bağımsız köy toplamı olarak kullanılmaz.
- Denetim raporu: `catalog/denetim_adana_cebelikozan_71_excel_20261203.md`.
