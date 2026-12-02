# 2 Aralık 2026 — Ağçasu ve Acıklı Excel kaynak-satır denetimi

## Sivas / Şarkışla – Emlak kazası Ağçasu (Akçasu)

Kaynak: `AĞCASU(1).xlsx`, `AĞÇASU` sekmesi, 61. satırda `1845 / 2079 numaralı nüfus defteri` açıklaması.

- Kaynak Excel 63–106. satırlar: **15 hane**, **44 erkek sıra kaydı**, 1–44 kesintisiz.
- Yazılı **11 farklı sülale**: TAR, KARAALİ, KÖSEMUSTAFA, KÖSE, UZUN, HAMZA, CURUK, İMAM, SUNDU, AHMEDKETHÜDA ve TAYLA **OĞULLARI**. Toplam 15 hane başlığı/sülale ataması.
- Önceki `catalog/sivas_hazir_aile_tercumeleri_guncel_koy_20261121.ndjson` içindeki **1845 tarihli Şarkışla/Akçasu kaydında 10 sülale** vardı. **İMAM OĞULLARI** eksik çıkınca mevcut 1845 kartına eklendi: 11. hane, 34. sıra, **Sancak Mustafa b. Mehmed, 27 yaş, 1818 Miladî doğum**, Excel 96. satır.
- Aynı katalogdaki **1840 Akçasu** kaydı **ayrı** tutuldu; buradaki verilerle birleştirilmedi.
- **Hane 14, sıra 39:** Yörükan Ali, 80 yaş, Excel'de Miladî doğum 1785; **1845−80=1765** ve baba adı boş. Baba adı ve doğum yılı uydurulmadı.
- **Hane 6, sıra 25:** Mehmed, 18 yaş, Excel'de doğum 1829; **1845−18=1827**. İlk kaynak yılı aynen korunuyor.
- Yaş–Miladî yıl hesabında **44 kaydın 42'si uyumlu, 2'si uyuşmaz** (tamamı otomatik hesap ölçütüyle; orijinal NFS ile teyit edilmedi).
- Yeni kaynak: `catalog/agcasu_1845_nfs2079_15_hane_44_erkek_20261202.ndjson`: 15 hane reisi, aile yazılışı, baba adı (varsa), yaş, doğum, kaynak Excel satırı, hane başına şahıs sayısı ve iki uyuşmazlık.
- Mevcut NFS fihristine bağlandı; yeni nokta veya yeni güncel köy kartı üretilmedi.

## Samsun / Çarşamba – Acıklı (Acıklu)

Kaynak: `ACIKLI KÖYÜ(1).xlsx`, `DEFTER LATİNCE` sekmesi, 3–85. satırlar.

- Excel'de **83 ardışık 'YEKUN' satırı** ve **18 ayrı hane numarası** görülüyor.
- **32 satırda Miladî doğum 1834 sonrası**. Bu 83 satır ilk 1834 sayımındaki 83 erkek olarak yorumlanmamalıdır; takip yıllarının ekleri ve doğum kayıtları içerir.
- Site `catalog/carsamba_1834_tercume_122_karye_sulale_parca_1_20261119.ndjson` / `carsamba1834-tercume-015-aciklu`: **18 hane, 50 erkek**, BOA NFS.d.975. İlgili köye `ek_excel_kaynak_denetimi` ve açık uyarı eklendi, **50 erkek sayısı değiştirilmedi**.
- Excel 2. hanede Yusuf Oğlu Osman (satır 21), hemen sonra `OĞLU ALİ` kaydı 3. haneye yazılıyor (satır 22). Çeşitli oğul/torun kayıtlarının hane anahtarlarını nesep belirlemeden **otomatik yeniden atamamak** gerekir.
- Excel'deki sülale kökleri önceden sitedeki **12 adlık Açıklu kaynak dizininde** büyük oranda bulunuyor: PAŞA MIÇI, YUSUF, MOLLA DERVİŞ, KARAKAŞ, SOYLU, BAKİ, KÖSE, SARI MUHAMMED, SEPER, BEKİR EFENDİ, KARA AHMED ve HATİP OĞULLARI.
- `DEFTER OSMANLICA` sekmesinin `openpyxl` ile okunan **hücre metinleri boş**; yalnız çalışma sayfası adı orijinal Osmanlıca görsellerin okunduğunu kanıtlamaz. Belge numarası eşleşmesi bağımsız defter kaynağına dayanıyor.
- Yeni sülale kartı açılmadı, kişilerin kaynak hane numaraları otomatik değiştirilmedi.

## Açıklar

Her iki Excel için özgün Osmanlıca NFS görüntülerinden varak ve nesep doğrulaması henüz yapılmadı. İlgili adres/yerleşim modern haritada daha önceki kartlar üzerinden kalır; bu denetimde yeni koordinat eklenmedi.
