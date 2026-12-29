# Kendini iyileştiren sistem (KR-73, Serhat 28 Kas 23:03)

> "1 ileri 2 geri yapmak istemiyoruz, kendi kendini iyileştiren bir sistem kurmaya çalışıyoruz."

Bu belge **neyi ölçtüğümüzü, neye karşı ölçtüğümüzü, bir değişikliğin nasıl kabul edildiğini ve döngünün ne sıklıkla döndüğünü** anlatır.
Var olan araçlar (proj_eval, take_eval, lab, check_takes, eval_rules) burada tek çatı altına girer; yenisi yazılmadan önce var olan kullanılır.

## 1. İlkeler

| # | İlke | Neden |
|---|---|---|
| 1 | **Her tahmin kayıtlıdır ve sürümlüdür.** Ne dedik, ne zaman, hangi kod / kural sürümüyle. | Sonradan "o gün ne bilerek ne dedik" ölçülemezse öğrenme olmaz. |
| 2 | **Her tahmin bir gerçekle ve basit bir referansla ölçülür.** Referans yapay zekâsız ve kuralsız: "sezon sırası", "sezon ortalaması × maç". | Kuralımız basit referansı geçmiyorsa değer katmıyor, karmaşıklığı taşımaya değmez. |
| 3 | **Bir değişiklik bütün katmanlarda ölçülür, sadece hedeflediği yerde değil.** | Projeksiyondaki bir düzeltme etiketi, eşleşme tahminini, tetikleri etkiler (bağımlılık çizgesi, §3). Git-gel buradan doğar. |
| 4 | **Ayar seti ≠ saklı set ≠ ileri test.** Kural ayar setinde geliştirilir, saklı sette karar anında bir kez ölçülür, sonra ileri testte (yazıldıktan sonraki haftalar) izlenir. | Aynı veriye bakarak ayarlanan kural o veriye uyar (overfitting). |
| 5 | **Aylar farklıdır.** Kasım'ın dinamiği (rol oturması, sakatlık birikmesi) Şubat'ın (takas, yeni roller) ve Mart–Nisan'ın (tank, dinlenme) dinamiği değildir; geçen sezonlar ay ay ölçülür, eşikler aya göre ayarlanabilir. | Bugün Kasım'a ayarlanan kural Mart'ta bozulur. |
| 6 | **Oyuncuya özel kural / madde yok.** Bir oyuncudaki hata bir kuralın örneğidir; düzeltme kuraldadır ve setle ölçülür. | KR-72 (f). |
| 7 | **Dış kaynak kontroldür, girdi değil** (KR-28, KR-72): farkın kaynağı bulunur, kazanan muhakeme genel kural olur ve setle ölçülür. | |
| 8 | **Maliyet de bir ölçüdür:** yorum sayısı, token, Actions dakikası. Doğruluğu artırmayan maliyet kesilir (KR-70, KR-71 örnek). | |

## 2. Ne tahmin ediyoruz (katmanlar)

| Katman | Tahmin | Kim üretir | Kim kullanır | Gerçek | Ölçü | Referans | Araç (durum) |
|---|---|---|---|---|---|---|---|
| **L0 Veri** | box, sakatlık, kadro doğru mu | collectors | herkes | Yahoo toplamı | fark sayısı | – | `checks.py` (var) |
| **L1 Oyuncu projeksiyonu** | haftalık maç, dakika, 9 kategori | `projections.py` (+ Claude'un dakika / rol ayarı) | L3, L4, site | biten haftanın box'ı | maç / dakika hatası, kategori hatası, değer (v) hatası | sezon ort. × takvim maçı | `tools/proj_eval.py` (var, haftalık) |
| **L2 Görüş** | ROS kademesi, dönem (now_range, window), senaryo | Claude (yorum görevi) | L1 (dakika), L3, site | dönemdeki gerçek sıra | kademe uzaklığı | o günkü sezon / düzeltilmiş sıra | `take_eval.py` (var) |
| **L3 Etiket** | ROSTER / BUBBLE / DROP / STREAM / WATCH / STASH, BUY LOW / SELL HIGH | `lib/tiers` + `site/build.py` | site (14 takım) | sonraki 14 günün sırası | TUT / AT isabeti, kaçan | sezon sırası ≤ 150 | `tools/eval_rules.py` (28 Kas) |
| **L4 Eşleşme tahmini** | kategori olasılığı, beklenen skor, kazanma şansı | site (projPair) ← L1 | site, Serhat'ın kadro kararı | haftanın sonucu | Brier / kalibrasyon ("%70 dediklerimizin %70'i mi tuttu") | yazı tura (0.25) | `tools/proj_eval.py` (28 Kas) |
| **L5 Tetikler** | hangi görüş yeniden yazılmalı | `events.py` | yorum görevi (maliyet) | yeniden yazımda görüş değişti mi; tetiklenmeyen görüş sonradan tuttu mu | isabet (tetik → değişiklik), kaçırma, maliyet | – | **yok** |
| **L6 Yorum metni** | okunur, veriyle tutarlı | Claude | site | Serhat'ın puanı, lint | lint hatası, altın set | – | `check_takes.py`, `lab.py golden` (var) |
| **L7 Tavsiye** | al / bırak (yalnız Underwood) | `advisor/` | Serhat | önerilen oyuncunun sonraki 2 haftası | isabet | – | **yok** |
| **L8 Oynama olasılığı** | maç oynama oranı (gp_rate), questionable şansı, dönüş tarihi | `projections.py`, events | L1, L3 | oynadı mı, ne zaman döndü | kalibrasyon, tarih hatası | sezon oynama oranı | kısmi (proj_eval maç hatası) |

## 3. Bağımlılık çizgesi

```mermaid
flowchart LR
  L0[L0 Veri<br/>box · sakatlık · kadro] --> L1[L1 Projeksiyon<br/>maç · dakika · kategori]
  L0 --> L8[L8 Oynama olasılığı<br/>gp_rate · questionable · dönüş]
  L8 --> L1
  L0 --> L5[L5 Tetikler<br/>events.py]
  L5 --> L2[L2 Görüş<br/>ROS · dönem · senaryo]
  L2 --> L1
  L2 --> L3[L3 Etiket<br/>ROSTER · DROP · ...]
  L8 --> L3
  L1 --> L4[L4 Eşleşme tahmini<br/>kategori % · beklenen skor]
  L2 --> L6[L6 Yorum metni]
  L1 --> L7[L7 Tavsiye<br/>Underwood]
  L3 --> S((Site))
  L4 --> S
  L6 --> S
  L7 --> R((Rapor))
```

Okuma: bir değişiklik çizgide nereye dokunuyorsa **oradan aşağı akan bütün katmanlar** yeniden ölçülür. Örnek: L8'deki maç oranı kuralı
(KR-66) L1'i, L3'ü ve L4'ü değiştirir.

## 4. Setler

| Set | İçerik | Neyi ölçer | Not |
|---|---|---|---|
| **A · Geçen sezonlar** | 2025-26 ve 2024-25 box'ı tam (Ekim–Nisan) | yalnız box'a dayanan kurallar: sıra eşikleri, form (son 14 / son 5), maç oranı, sıcak seri regresyonu, BUY LOW / SELL HIGH, L1'in formül kısmı | görüş (L2) yok; **ay ay** raporlanır |
| **B · Bu sezon kesitleri** | 10 Kas'tan itibaren 3 günde bir kesit (o günün görüşleri, kadrolar, notlar) | L2 + L3 (+ L1 sonra) | **tek haftalar ayar, çift haftalar saklı** |
| **C · İleri test** | her Pazartesi yeni kesit kendiliğinden eklenir | her şey | kural yazıldıktan sonraki veriyle: en dürüst test |
| **D · Vaka setleri** | altın yorumlar, dış kaynak ayrışmaları, Serhat'ın şikâyetleri (oyuncu adıyla değil, durum olarak) | L6, L2 muhakemesi | yorum talimatı değişince bir kez koşar (maliyetli) |

## 5. Karne ve kapı

- **Karne** (`tools/karne.py`, tek komut): her katmanın ölçüsü, her sette, referansla yan yana; `--before REF` ile iki kod sürümünün farkı ve
  değişen kararların kaçı gerçeğe yaklaştı / uzaklaştı. Çıktı `reports/karne/latest.md` + tarihli kopya.
- **Gürültü bandı:** her ölçü için önyükleme (bootstrap) ile güven aralığı; bandın içindeki fark "değişmedi" sayılır.
- **Kapı** (bir kod / kural değişikliği ana dala girmeden önce):
  1. Hedef ölçü ayar setinde iyileşir **ve** saklı sette kötüleşmez.
  2. Başka hiçbir katmanın ölçüsü gürültü bandının dışında kötüleşmez (kötüleşiyorsa bilerek kabul: Serhat onayı + karar kaydına not).
  3. Maliyet ölçüsü (yeniden yazılacak görüş sayısı) yazılır.
  4. Karar kaydına (kararlar.md) ölçü farkıyla girer: "KR-n: isabet %76 → %79 (ayar), %75 → %77 (saklı)".
- **Testte:** her katmanın onaylı çizgisi `reports/eval/baseline*.json`; `pytest` çizginin altına düşüşü kırmızı yapar (ilk örnek: `tests/test_eval_rules.py`).

## 6. Döngü

| Sıklık | Ne olur | Kim |
|---|---|---|
| Her hat çalışması | L0 kontrolleri; tahminlerin kaydı (L1 proj_hist, **L4 eşleşme tahmini**) | hat (dakika: ihmal) |
| Her Pazartesi | biten hafta ölçülür (proj_eval, take_eval); C setine yeni kesit; karne; **en kötü 3 ölçü** → iyileştirme kuyruğuna hipotez (oyuncu değil, kural) | zamanlanmış görev (yerel hesap, Actions değil) |
| Hipotez başına | ayar setinde dene → kapı → Serhat onayı → ana dal → ileri testte izle | sohbet |
| Ay başı | A setinde o ayın geçen sezon dinamiği: eşikler bu aya uyuyor mu | zamanlanmış görev |
| Hafta içinde | dış kaynak (Dan, BM), şikâyet, karne → yorum kuralı önerisi `docs/claude_yorum_aday.md`'ye; etkin talimat değişmez (KR-74) | sohbet |
| **Salı 00:47 (Pazartesi gecesi)** (haftalık iyileştirme turu, `docs/gorevler/iyilestirme.md`) | karne → biriken aday kurallar → **D seti bir parti** → kapı → geçerse talimatın yeni sürümü (KR-74) | zamanlanmış görev |
| **Salı 09:17** (denetim, `docs/gorevler/denetim.md`; Serhat 29 Ara) | turun backlog maddelerini bağımsız yeniden hesaplar (doğrulandı / kısmen / itiraz, not ekler); turun bulgularının tipinden en çok 3 yeni iyileştirme alanı önerir (ayar / test ayrımı, aşırı uyum kontrolü; zayıf ve red de yazılır). İtiraz edilen maddeye Serhat bakana kadar kimse dokunmaz | zamanlanmış görev |
| Dış kaynak geldiğinde | KR-72 yöntemi; kazanan muhakeme → aday kural (Pazartesi sürüme girer) | sohbet |

## 7. Plan (sıra)

| # | İş | Çıktı | Durum |
|---|---|---|---|
| 1 | **A seti: geçen sezon testi** — ay ay "sonraki 14 günü ne tahmin ediyor": sezon sırası, son 14, son 5, karışım; sıcak / soğuk seri ne kadar geri döner; maç oranı; gri bölge eşikleri | `tools/sezon_testi.py`, `reports/karne/sezon_testi.md` | ilk koşu 28 Kas (bulgular §9) |
| 2 | **L4 tahmin kaydı + kalibrasyon** — hafta başlamadan önceki projeksiyon ve diziliş zaten `proj_hist/W<n>.json`'da saklı; `tools/proj_eval.py` sitedeki aynı formülle kategori olasılıklarını yeniden kurar ve hafta bitince Brier, bant bant kalibrasyon, eşleşme kazananı Brier ve beklenen skor hatasını yazar (hat her hafta kendiliğinden) | `reports/proj_eval/W<n>.md` | yapıldı 28 Kas (W5: Brier 0.13; %50–62 dediğimizde %69, %62–85'te %79, %85+'da %93 tuttu) |
| 3 | **Karne birleştirici** — proj_eval + take_eval + eval_rules + L4 tek raporda; B setinde ayar / saklı ayrımı; C seti kendiliğinden | `tools/karne.py` → reports/karne/latest.md | yapıldı 28 Kas (L1, L2, L3 ayar / saklı, L4, A bu ay); C seti: eval_rules kesitleri veri biriktikçe kendiliğinden uzar |
| 4 | **Kapı** — her katmanın çizgisi ve pytest; karar kaydına ölçü farkı | `reports/eval/baseline_*.json`, testler | kısmen (L3) |
| 5 | **L5 tetik ölçümü** — tetiklenen gözden geçirmelerin kaçı görüşü değiştirdi; tetiklenmeyen kaç görüş sonradan bant dışına düştü | karnede L5 | sırada |
| 6 | **D seti** — vaka setini oyuncu değil durum olarak yaz; talimat değişince koş | `tests/cases/vaka.json`, `tools/vaka.py`, `tests/cases/README.md` | hazır (30 Kas, 10 vaka) |
| 7 | **İyileştirme kuyruğu** — K727–K733 ve gri bölge ayarı bu döngüyle, ölçerek | backlog | 1–4'ten sonra |

## 8. Bilinen sınırlar
- Geçmiş kesitlerde sakatlık listesi, haftalık projeksiyon ve görüşün dakika bağımlılıkları (deps / proj) saklı değil; B seti bu yüzden L3'ü
  tam ölçmez. Çözüm: 2. adımla birlikte bunlar da günlük saklanır (küçük dosyalar), C seti tam olur.
- Geçen sezonda bizim görüşlerimiz, kadrolarımız ve Yahoo eşleşmelerimiz yok: A seti yalnız box'a dayanan kuralları ölçer.
- Örneklem küçük (14 takım, ~150 oyuncu): gürültü bandı geniş; küçük farklara karar verilmez.

## 9. İlk bulgular (Set A, 28 Kas; 2024-25 + 2025-26, 40 kesit, ufuk 14 gün)
- **Sezon sırası her ayda en iyi tahminci.** ρ 0.52–0.68; son 14 gün 0.43–0.61, son 5 maç 0.40–0.59. 0.6 sezon + 0.4 son 14 karışımı sezonla
  aynı (fark ≤ 0.02). Top 150 isabeti: sezon %67–77, son 14 %65–71. → Son 14 / son 5'e dayanan kurallar (KR-41 gri bölge, BUBBLE → ROSTER
  yükseltmesi K727) veriyle desteklenmiyor; eval_rules ile kapatılıp ölçülecek.
- **Seriler geri döner:** sıcak seri (son 14 sezondan 40+ sıra iyi) sonraki 14 günde yolun ~%55–85'ini sezona geri gider (ortanca ~0.7);
  soğuk seri ~%80 döner. İstisna 2025-26 Kasım soğuk serisi (0.45): sezonun başında soğuk başlangıç daha kalıcı (rol oturuyor).
- **Sınır bölgesi yazı tura:** sezon sırası 120–180 olanların %46–58'i sonraki 14 günde Top 150'de. BUBBLE'ın gerçek anlamı bu.
- **Oynama oranı ay ay düşer:** ilk 150'nin takvim maçlarının %78–83'ü (Kas–Ara) → %74–77 (Oca–Şub) → %67–68 (Mar). Maç oranı kuralı (KR-66)
  ve projeksiyonun maç beklentisi Mart'ta bu düşüşü bilmeli.
- **Şubat (takas ayı) en öngörülemez ay** (2025-26 ρ 0.52; 2024-25'te belirgin değil).

## 10. Sapma ayrıştırması ve yorum puanı (F223, Serhat 29 Kas 00:00)
> "Toplam rank işi çözmez, daha çok boyutlu olması lazım… ROS 150+ dediğimiz adam 120. oynuyor ve sebebi %80 üçlük atmasıysa bunun yorumlarda
> olması lazım ve bizim tahminimizle ilgili bir düzeltmeye gitmememiz lazım."

Sıra tek boyutlu bir sonuçtur; neden yanıldığımızı söylemez. Her oyuncu-dönem (hafta ya da görüşün dönemi) için:

**1. Kategori kategori karşılaştırma:** projeksiyon ↔ gerçek; 9 kategori + **dakika** + **maç**. Fark değer (z) cinsinden.

**2. Farkı nedenlerine böl** (sırayla, her adım bir öncekinden kalan farkı açıklar):

| Neden | Ölçü | Kalıcı mı | Sonuç |
|---|---|---|---|
| Maç | oynanan − beklenen maç | sakatlık / dinlenme düzenliyse evet | maç oranı kuralı (L8) |
| Dakika | maç başı dakika farkı | 5+ maçtır sürüyorsa evet | görüşün dakikası (L2), projeksiyon |
| Kullanım / rol | dakika başı şut, asist, ribaund farkı | ilk beş / rol değiştiyse evet | rol varsayımı |
| İsabet | FG / FT / 3P yüzdesi farkı (kariyerine göre) | çoğunlukla hayır (geri döner; §9) | **düzeltme yok**, yorumda anılmalı |
| Gürültülü savunma | top çalma / blok farkı | çoğunlukla hayır | **düzeltme yok**, yorumda anılmalı |

**3. Karar kuralı:** düzeltme hipotezi yalnız kalıcı nedenden ve en az N maç sürdüyse (N karnede ölçülerek seçilir; §9: seriler ~%70–80
geri döner). İsabet ve savunma şansı projeksiyonu değiştirmez; geçen sezon testi (Set A) "bu sapma ne kadar sürer" sorusunun ölçüsünü verir.

**4. Yorumun puanı** (o dönemde yazılmış notlar ve görüş):
- **Doğruluk:** yorumdaki olgular (dakika, sayı, ilk beş, tarih) veriyle tutuyor mu (otomatik; check_takes'in genişlemesi).
- **Kapsam:** dönemin asıl sapma nedeni (ör. %80 üçlük) yorumda anıldı mı (otomatik: neden → anahtar kavramlar).
- **Tutarlılık:** not ↔ görüş ↔ etiket aynı şeyi söylüyor mu (otomatik kısmen; gerisi haftalık turda örneklemle).
- **Öngörü:** görüşün koşulu / senaryosu olanı karşıladı mı ("Duren dönünce yedeğe" dendi, döndü, yedeğe geçti mi).
Örnek: ROS 150+ dediğimiz oyuncu dönemde #120; ayrıştırma "isabet: 3P %80, kariyeri %36" der → projeksiyon düzeltilmez; notlar
"sıcak üçlük, geri dönecek" demişse kapsam ve öngörü tam puan, hiç anmamışsa kapsam puanı düşer.
