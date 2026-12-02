# 2 Aralık 2026 — Bursa Çeltikçi ve Çorum Kargı Excel kaynak denetimi

## 1. Çeltikçi — Kirmasti, 1839

**Kaynak:** `1 NOLU TERCÜME TASLAĞI(3).xlsx`, `ÇELTİKÇİ (2)` sekmesi, 79. satırdaki başlık: **ÇELTİKÇİ KARYESİ, KİRMASTİ KAZASI, 1839, BOA NFS.d.1462**.

- **39 hane** (1–39 eksiksiz), **82 numaralı şahıs** (1–82 eksiksiz ve tekrar yok).
- **36 ham sülale/lakap yazımı**: **28** yazılış açıkça `OĞULLARI` ile biter, **8** ise `MEZAKZADE`, `SÜNGÜLLÜ`, `İMAM HANESİ`, `KAHVECİLER`, `BURSALILAR`, `KARALAR`, `KOCALAR`, `DAYILAR` gibi farklı unvan/lakap formları taşır. İkinci grup `OĞULLARI` diye otomatik değiştirilmedi.
- Hane reisleri için **hane, ham sülale, ham reis adı, baba adı, yaş, Miladî doğum yılı ve Excel satır numarası** korundu.
- Asıl 82 kişi içinde 2 yaş/Miladî doğum uyuşmazlığı: **sıra 2 Süleyman b. Ali** 15 yaş / 1821 (1839−15=1824), **sıra 24 Haşim b. İsmail** 15 yaş / 1821 (aritmetik 1824).
- **Sıra 23 Süleyman b. Hüseyin:** yaş sütununa `1250` yazılmış (muhtemelen Hicrî kayıt), Miladî 1834; `1250 yaş` kabul edilmedi.
- **Sıra 63 Abdullah b. İsmail:** yaş sütununda `1255`, Miladî doğum alanında `189`; eksik/hatalı tarih uyarısı, kesin düzeltme yok.
- Aynı sekmenin 163–166. Excel satırlarında ayrıca **4 tevellüd kaydı** var: `25A Ömer b. Hasan 1839`, `34A Kasım b. Ali 1842`, `3A Mehmed b. Ali 1842`, `46A İbrahim b. İsmail 1839`. Bunlar **82 numaralı şahıs sayımına yeniden eklenmedi**.
- Dosyanın ilk `ÇELTİKÇİ` sekmesinde ayrıca **Fene karyesi / Çankırı 1836 / NFS.d.1834** başlığı ve kısmi satırlar var; **Çeltikçi ile birleşmedi**.
- **Yeni veri kaynağı:** `catalog/kirmasti_celtikci_1839_nfs1462_39_hane_82_erkek_20261202.ndjson`; tek mevcut `kaza-nfs-fihristleri.html` sayfasına bağlandı. Güncel köy koordinatı ve kesin eşleşme üretilmedi.

## 2. Kargı — Çorum, 1840

**Kaynak:** `ÇORUM KARGI 1840(1).xlsx`, `Sayfa1`, 33. satırdaki başlık: Kargı kazası 1840, **BOA NFS.d.1865**.

| Tarihî mahalle | Hane | Erkek | Kaynak Excel satırları |
|---|---:|---:|---|
| İmambeğ | 92 | 226 | 35–126 |
| Mihrîhatun | 92 | 212 | 127–218 |
| Orta | 52 | 144 | 219–270 |
| **Toplam** | **236** | **582** | 272–275'te özet |

- **236 hane kaydının tümü**, önceden mevcut `catalog/kargi_1840_nfs1865_236_hane_sulale_20261202.ndjson` dosyasındaki **3 mahalle kaydında** yer alıyordu. Yeni 236 hane yeniden oluşturulmadı.
- Her mahallede hane numaraları **1'den son numaraya kadar kesintisiz**, 92+92+52=236 ve 226+212+144=582.
- Eski katalogda `defterler[].hane/erkek` boştu; şimdi **özgün Excel özet rakamları** bu alanlara ve `kaynak_sayim_denetimi` notuna kaydedildi.
- `kaza-nfs-fihristleri.html` içinde ilgili katalog artık ek kaynak olarak gösteriliyor. Yeni il/ilçe/köy menüsü açılmadı; mahalleler modern köy olarak kabul edilmedi.

## Durum

İki kaynak Excel'in toplu sayım yapısı ve mevcut kayıt bağlantısı karşılaştırıldı. **Orijinal Osmanlıca nüfus defteri fotoğrafları okunmadığından** şüpheli yazılışlar, modern yer eşleşmeleri ve tarih uyuşmazlıkları kesin hükme bağlanmadı.
