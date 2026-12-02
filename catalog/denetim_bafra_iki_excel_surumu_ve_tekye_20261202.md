# Bafra 1835 — İki Excel sürümünün kaynak denetimi (02.12.2026)

## Karşılaştırılan dosyalar

1. `1835 bafra köyleri nufus sayımı (Otomatik kaydedildi)(1).xlsx` — **117 sekme**.
2. `1835 bafra köyleri nufus sayımı(2).xlsx` — **124 sekme**.

Karşılaştırma `tüm köyler` sekmesinde yerleşim + hane no + ham lakap/şahıs metni üçlüsüne göre yapıldı. Modern soyadı ve aile kaynak notları sülale adı yerine kullanılmadı.

| Ölçüt | Otomatik kaydedilen | İkinci dosya |
|---|---:|---:|
| `tüm köyler` dolu veri satırı | 1.851 | 1.837 |
| İki dosyada ortak yerleşim/hane/lakap kayıt sayısı | 1.829 | 1.829 |
| Yalnız o sürümdeki üçlü sayısı | 22 | 8 |

**Yalnız ilk dosyada bulunan 22 kayıt:** Hacı Çırak'ta 21 şahıs/hane dizin satırı ve Pelit Bükü 51 numaralı hanede boş lakap alanı. Hacı Çırak dizini eski sitede zaten mevcut olduğu için silinmedi.

**Yalnız ikinci dosyada bulunan 8 kayıt:** Tekke (Tekye) için 7 hane-lakap kaydı ve Pelit Bükü 51 numaralı hanede **Hatipoğlu Hüseyin** açıklaması. Pelit Bükü 51 numaralı hane eski site dizininde zaten **HATİPOĞULLARI** adıyla bulunuyordu; ikinci kaynak bu okumayı destekler.

İki sürümde ortak yerleşim/hane/lakap üçlüsüne sahip **34 kayıtta güncel soyadı veya özel kaynak açıklaması farklıdır**. Güncel soyadı/aile görüşme verileri, Osmanlı arşivince doğrulanan sülale adı veya doğrudan soy kanıtı gibi yayımlanmadı.

## Tekye (Tekke) 7. hane

İkinci dosyanın `tekye` sekmesinde hane 7 ve sıra 21–22:
- **Yarıcı Mehmed**, yaş 35.
- **Üvey oğlu Ali**, yaş 8.
- Reft/minhu şeklinde hareket notları var, kesin yorum eklenmedi.

Mevcut tarihî `TEKYE` sülale dizini haneler 1–6'yı içeriyordu. **7. hane Yarıcı Mehmed bilgisi** ham hane/lakap notu olarak `catalog/bafra_1834_nfs972_tarihi_sulale_dizini_a_t_20261120.ndjson` kaydına eklendi. Yeni bir `YARICIOĞULLARI` soy zinciri oluşturulmadı.

## Tek fihrist

Aynı karyelerin A–T ve T–Z tarihî sülale dizinlerindeki satırları kaynakları korunarak **94 tekil tarihî karye** altında birleştirildi:

`catalog/bafra_1834_nfs972_94_tarihi_karye_birlesik_sulale_20261202.ndjson`

- 94 tekil tarihî karye.
- 1.468 karye–sülale adı ilişkisi (bir kişi veya hane sayısı değildir).
- 1.484 sülale/hane dizini girdisi (kaynakta birden çok hane tek girdide olabileceğinden gerçek hane toplamı değildir).
- Mevcut `kaza-nfs-fihristleri.html` dosyasına kaynak olarak bağlandı.
- Güncel köy eşleştirmesi belirsiz olanlara koordinat eklenmedi; haritada sahte nokta veya yeni ayrı köy menüsü oluşturulmadı.

## Yayın ve doğruluk sınırı

GitHub dosya kayıtları ve bağlantıları doğrulandı. Canlı sitede yeni katalogların gerçekten yüklendiği ve tarayıcıdaki haritanın aynı veriyi kullandığı ayrıca test edilmeden yayımlandı denemez. Kaynak yılları `NFS.d.972` nüfus defterinin 1834–1844 kayıtlarıyla ilişkilidir. Bu birleştirme `NFS.d.990` hane sayılarıyla otomatik soy bağı kurmaz.
