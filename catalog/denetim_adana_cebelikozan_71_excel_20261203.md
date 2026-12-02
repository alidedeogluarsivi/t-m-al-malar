# 3 ARALIK 2026 — CEBEL-İ KOZAN 1851 EXCEL ÇAPRAZ DENETİMİ

**Kaynak:** `ADANA(2).xlsx` / `Sayfa1`, "CEBEL-İ KOZAN 1851 TARİHLİ NÜFUS DEFTERLERİ FİHRİSTİ". İki ayrı, yan yana altı sütunlu fihrist bloğu vardır.

## Sayısal denetim

| BOA NFS.d. | Kaynak başlığı | Hane toplamı | Erkek sıra toplamı |
|---|---:|---:|---:|
| 3712 | 35 | 336 | 663 |
| 3713 | 4 | 72 | 133 |
| 3714 | 19 | 221 | 363 |
| 3715 | 13 | 94 | 188 |
| **GENEL** | **71** | **723** | **1.347** |

Bu sayılar farklı aşiret, yerleşim, mahallî bölüm ve eksik başlıkları da içerir; **71 bağımsız köy, 723 farklı köy hanesi veya 1.347 kesin kaza nüfusu diye açıklanmamalıdır**.

## Kaynak sıra numarasının düzeltilmesi

Mevcut `catalog/cebelikozan_1851_nfs3712_3715_71_fihrist_20261202.ndjson` 71 satırı içeriyordu, ancak kayıt sırası Excel'deki **sol 1–36** ve **sağ 37–71** fihristini satır satır dönüşümlü aktardığından `id` ek numarası arşiv fihrist sıra numarası değildir.

**71 var olan kaydın hiçbiri yeniden üretilmedi.** Her birine:
- `excel_kaynak_sira`: özgün 1–71 sıra numarası;
- `excel_satir`: Excel'deki kaynak satır;
- `excel_sutun_bloku`: sol veya sağ blok;
- `kayit_turu`: başlık türü;
- `eslesme_kesin:false`: güncel coğrafî eşleşme teyitsiz;
eklenmiştir.

**71 kaynak sıra numarasının her biri tekildir ve 1–71'i eksiksiz kapsar.**

## Tarihî başlık türleri

| Kaynak türü | Satır sayısı |
|---|---:|
| AŞİRET / TOPLULUK BAŞLIĞI | 56 |
| TARİHÎ YERLEŞİM ADAY BAŞLIĞI | 8 |
| YERLEŞİM ALT BÖLÜMÜ / MEVKİ AÇIKLAMASI | 6 |
| ADI EKSİK KAYNAK BAŞLIĞI | 1 |
| **TOPLAM** | **71** |

**59. kaynak sırasında** `defter başdan eksık yerlesım adı yok` yazıyor; bu, yerleşim adı değil **adı bulunmayan kaynak başlığıdır**. Aşiret yazanlar da köy sayılamaz. Yerleşim adayları kendi dönemlerindeki bağımsız karyeler olabilir, ancak asıl defterden teyit edilmemiştir.

## Sonuç

Adana çalışma kitabındaki mevcut 71 kaynak satırı ve toplamları GitHub arşivindeki kayıtlara uyumludur. **Yeni 71 köy kartı oluşturulmadı**; kaynak sıra/başlık türü denetimi mevcut dosyanın üzerinde yapıldı. Modern köy/koordinat uydurulmadı ve diğer defterlerden nesep türetilmedi.

**Açık işlem:** Osmanlıca defter görsellerinden başlıkların ve NFS.d.3712–3715 kapsamının teyidi; gerçek yerleşimler ve aşiretlerin farklı tiplerde gösterilmesi; sitedeki ilgili canlı görünümün kontrolü.
