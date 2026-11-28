# Claude yorumları ve haberler: şu anki düzen (sunum işi için brief)

Serhat 5 Kas 2026, 21:24: "şu anki düzende ne çeşit yorumlar var, roto ile bağlantısı, weekly review vb tetikleyiciler; quick catch-up'ı
da unutma". Bu dosya, sitede yorumların ve haberlerin **nasıl sunulacağını** yeniden tasarlayacak sohbet için hazırlandı. Kod / kural
değiştirmez; olanı anlatır. Tasarım kuralları `docs/tasarim.md`'de (S9, K131, K135, K138), yorum kuralları `docs/claude_yorum.md`'de (v10).

---

## 1. Akış: veriden sitedeki karta

```
ESPN (box, sakatlık, takvim) ─┐
ESPN fantasy haber + RotoWire ┼─> hat.yml (GitHub Actions) ─> collectors/events.py ─> events.json (yazılacak olaylar)
lig kadroları (Yahoo / elle)  ┘                                                             │
                                                                                            v
                                     zamanlanmış "Claude yorumları" görevi (Sonnet; v10 temizliğinde bir kez Opus)
                                                                                            │
                         advice.json (yorumlar)  ·  player_state.json (görüş)  ·  player_notes.json (oyuncu dosyası)
                                                                                            │
                                                         site/build.py ─> site/template.html (oyuncu kartı, Games, Quick catch-up)
```

**Saatler (Amsterdam, kış):**

| Ne | Saat | Not |
|---|---|---|
| Hat (veri) | 06:10, 06:40, 07:10, 07:30, 11:30, 17:20 | + her `data/run_request.txt` push'unda; siteyi de o yayınlar |
| Claude yorum görevi | 06:50, 07:50, 18:50 | veri 15 dk'dan eskiyse önce hattı tetikler; olay yoksa hiçbir şey yazmaz |
| Sabah raporu (Underwood'a özel, sitede değil) | 08:40 | |
| Haftalık iyileştirme turu | Salı 00:47 (Pazartesi gecesi) | kuralları puanlara göre düzeltir |

Gece maçları ~04:00–06:30 arasında biter → sabah 06:50 / 07:50 koşuları gecenin notlarını yazar. Akşam 18:50 koşusu çoğu gün
sadece maç öncesi sakatlık / haber olaylarını bulur.

---

## 2. Yorum türleri (`kind`) ve tetikleyiciler

Her yorum `advice.json` → `players.<isim>[]` içinde: `{"id", "kind", "date", "at", "text", "rv", "group"?}`. `id` olayın kimliğidir;
yazılan olay bir daha gelmez (`events_state.json` → `done`). Olayları `collectors/events.py` seçer (yapay zekâ yok), metni Claude yazar.

| kind | id biçimi | tetikleyen | ne zaman | zorunlu mu | uzunluk |
|---|---|---|---|---|---|
| `game` | `game:<isim>:<maç günü>` | maçta 10+ dk oynayan herkes (takip edilenler her zaman); 3 kademe: **1** görüşe dokunan / olağandışı gece (dakika / ilk 5 değişimi, dönüş, çok iyi / kötü gece), **2** ilk 100 dışı + 20+ dk (çoğu boştaki: "rol gerçek mi?"), **3** ilk 100, normal gece; `rest_night` = takım 3+ asını dinlendirdi | maç bittikten sonraki ilk koşu | kademe 1 evet | en çok 2 cümle, önce hüküm ("Nothing changes: Top 50.") |
| `injury` | `injury:<isim>:<gün>` | yeni Out (ESPN raporu) + `affected`: dakikası artacak takım arkadaşları | rapor değişince | evet | 2–4 cümle |
| `status` | `status:<isim>:<gün>:<hash>` | sakatlık raporunun **metni** değişti (dönüş tarihi, ilerleme) ve uzun yokluk / takip edilen oyuncu | rapor değişince | büyük oyuncuda evet | 2–4 cümle |
| `status` (maç içi) | `status:<isim>:ingame:<haber saati>` | **v10 (5 Kas):** haber başlığında "left the game / did not return / sprain / MRI …" (rapor gelmeden) | gecenin ilk koşusu | evet | ne biliniyor, benzer sakatlıkta kaç maç kaçırdı, kim kazanır |
| `news` | `news:<isim>:<haber saati>` | rol haberi: "out of the rotation, minutes restriction, cleared, season debut, will return, G League, signed / waived …" | haber gelince | büyük oyuncuda evet | 2–3 cümle |
| `trade` | `trade:<isim>:<eski>><yeni>` | takım değişti | takas günü | evet | 2–4 cümle |
| `watch` | `watch:<isim>:<madde>:<hit|miss|expired>` | oyuncu dosyasındaki ölçülebilir izleme maddesi sonuçlandı (ör. "6 maçta 22+ dk") | sonuçlandığı koşu | evet | ne oldu, görüş ne oldu |
| `review` ("Weekly review") | `review:<isim>:<gün>` (+ `:v<N>` kural değişti, `:due` görüşün dönemi bitti, `:v10` 5 Kas yeniden yazımı) | görüşü yok / **7 günden eski** / eski kuralla yazılmış / dönemi (ör. "until Lively returns ~Nov 12") geçti; kapsam: 14 takımın kadroları + sezon sırasına göre en iyi 100 boştaki (~280 oyuncu) | her koşuda en çok 20 (bütçe) | `:due` evet | 2–4 cümle; görüşün tamamı |
| takım notu | `team:<takım>:<gün>:<eksikler>` (`advice.json` → `teams`) | aynı takımda aynı eksik(ler) yüzünden dakikası artan 2+ oyuncu | maç notlarıyla | – | 1–2 cümle; oyuncu yorumunda `group` ile bağlı |

**Kapalı:** dış kaynak tetikleyicisi (`expert_due`: BBM / Dan / Yahoo görüşü bizimkinden ayrışınca review). 5 Kas (Serhat): dış
kaynaklar sadece kontrol; hiçbir olay açmaz, yorumda anılmaz.

**Kısa yokluklar:** 1–3 günlük (ESPN dönüşü yakın, Day-To-Day) yokluk ayrı yorum almaz; başka bir yorumda tek cümle.

**Bütçe** (`data/nba/<sezon>/budget.json`): gece en çok 300 maç notu, koşu başına en çok 20 review; zorunlular (must) her zaman önce.
Pratikte bir gecede 100–200 maç notu çıkar.

---

## 3. Görüş (`player_state.json` → sitede rozet)

Her oyuncu için tek, kalıcı görüş (v9 / v10; etiket yok, eylem kelimesi yok):

| alan | anlamı | örnek |
|---|---|---|
| `tier` (Now) | bu dönem için beklenen maç başı kademe; sakatsa `null` | `Top 50` |
| `role` | `own` (kendi rolü) / `borrowed` (biri yokken) / `out` (sakat) | `borrowed` |
| `window` | dönemi, ≤ 28 karakter | `until Lively returns ~Nov 12` |
| `ros` | sezonun kalanı, oynadığı maçlarda maç başı | `Top 120` |
| `upside`, `upside_p`, `upside_if` | gerçekleşmesi belirsiz fırsatın kademesi, ihtimali (low / mid / high), şartı | `Top 25`, `low`, `Doncic misses time` |
| `now_why` (v10) | tek cümle "neden şimdi" (≤ 110 karakter) | "Starting at center with Lively out; blocks in every game so far." |
| `changes` | görüşü ne değiştirir | |
| `return` | sakatsa beklenen dönüş günü (Claude'un; ESPN'den farklı olabilir) | `2026-11-28` |
| `rank_now`, `rv`, `at`, `proj` | o anki sıra, kural sürümü, zaman, haftalık projeksiyon ağırlıkları | |

Kademeler: Top 10 / 25 / 50 / 80 / 120 / 160 / 160+ (14 takım × 10 başlangıç ≈ 140 oyuncu oynuyor).
Sitede `D.tags[isim]` (build.py) → `TAGB9` rozeti: `NOW T80 → ROS T50 ↑25 mid` (oyuncu kartında, listelerde, Quick catch-up'ta).

---

## 4. Oyuncu dosyası ve geçmiş (şu an sitede yok)

- `player_notes.json` (Claude yazar): `story`, `question`, `watch` + `watch_rules`, `profile`, `injuries`, `opportunity` ("X yokken N dk"),
  `log` (tarihli olaylar), `arc` (ay ay / sezon sezon), `draft`. **Sitede gösterilmiyor** (sadece yorum yazarken ve sabah raporunda kullanılıyor).
- `data/nba/player_history.json` (yapay zekâsız, 5 Kas): üç sezonun rolü, yoklukları ve dönüş rampası, takım arkadaşı varken / yokken,
  kategori oynaklığı, bizim eski görüşlerimiz. **Sitede yok.**
- Sunum için fırsat: "Player file" bölümü / sekmesi bu ikisinden beslenebilir (izleme maddelerinin ilerlemesi, "X yokken" tablosu,
  sakatlık geçmişi).

---

## 5. Haberler ve RotoWire bağlantısı

- `collectors/news.py` (hat'ta): iki kaynak: **ESPN fantasy haber akışı** (oyuncu başına; metinlerin çoğu RotoWire yazımı, `ty: "Rotowire"`)
  ve **RotoWire NBA RSS** (genel akış, başlıktaki isimle eşlenir; `src: "rw"`). Sadece **başlık + tarih + link** saklanır, haber metni
  saklanmaz ve sitede gösterilmez (telif). Box-score özeti başlıkları ("23 points … FG") atlanır (`BOXRE`; maç satırı zaten var).
- `data/nba/<sezon>/raw/news.json`: oyuncu başına son 3 başlık, en çok 21 günlük (site bunu okur, `D.news`).
- `data/nba/<sezon>/news_log/YYYY-MM.jsonl`: **sezon boyu bütün başlıklar** (Claude son 12'sini okur; site okumuyor).
- Kapsam: lig kadroları + Claude'un görüş yazdığı ~280 oyuncu.
- Yorumla bağ: build.py her yorumun **dayanağını** (`basis`) veriden kurar (`_basis`, build.py ~632): maç satırı / sakatlık notu + ESPN
  dönüşü / haftalık taramada sezon özeti / takas; ve yorumdan önceki **en yeni başlık** (`basis.n`, kaynağı "RotoWire" ya da "ESPN").
  Oyuncu kartında yorum, `basis.n`'i aynı olan başlığın altına iç içe konur; maç başlıkları maç kartına (rakip adı + "points/rebounds"
  kelimeleriyle) eşlenir.
- Tetikleyici olarak haber: `news` (rol kelimeleri), `status` (sakatlık raporu metni), v10'dan beri maç içi sakatlık kelimeleri
  (yukarıda). Haberin kendisi yorum yazdırmaz; bu kelimelerden biri varsa olay açılır.

---

## 6. Sitede nerede görünüyor (dev, 5 Kas akşamı)

| Yer | Kod | Ne gösteriyor | Kural |
|---|---|---|---|
| **Oyuncu kartı → "Claude & news"** | `feedBlock()` template.html ~6478 | Başlıklı kartlar, yeniden eskiye: **Game** kartı (W/L simgesi, "Game · @ SAC · W by 13", box satırı, o maçın başlıkları, altında mor Claude balonu), **Injury / News** kartı (başlık + link, altında ona bağlı Claude yorumu), **Weekly review** kartı (sezon özeti + yorum), **Note / Watch / Trade**. En yeni balonda görüş rozeti (`NOW … → ROS …`) ve **NEW** (yazıldığı kural = geçerli kural). Telefonda 1 kart açık, kalanı "Older (N)". | K138 (seçenek A), K160 |
| **NBA → Games, maçın altı** | `gNotes()` ~6192 | O maç gününün yorumları (game / injury / status / news / watch / trade; weekly review yok), tek satıra katlı: "Claude's takes · 4 — James, Embiid, Brown +1"; açınca isim + dayanak satırı + yorum | K131, K17 |
| **NBA → Games, üstte "Quick catch-up"** | `HL` ~6199 | Açılır kart, durumu hatırlanır (≥1080 px açık, altı kapalı). **Injuries tonight**: o geceki haber başlıklarından ciddi olanlar (left the game, sprain, MRI…), sadece kadrolu ya da 20+ dk oynayanlar, önce benimkiler ve rakibin, en çok 4. **Free agents worth a move**: Claude görüşüne göre boştakiler, en çok 4: Şimdi ya da ROS Top 120; upside Top 120 ve ihtimal mid / high (v10); en az bir hafta sürecek ödünç rol (v10: daha kısası yok); ya da rotasyon arkadaşları çıkıp dakikası 6+ arttı. Satırda: neden (Top N now / short term / upside Top N (mid)), rozet, o geceki satır, % sahiplik, **Claude: `now_why`** (v10; eskiden son yorumun ilk cümlesiydi). | K135 + v10 |
| Listeler (Players, takım sayfası, waiver) | `TAGB()` | Görüş rozeti (FA'larda) | K84 |
| Take Tracker (özel sayfa, Serhat) | `tools/take_tracker.html` | Bütün yorumlar, puanlama, görüş geçmişi | – |

**Önemli sınır:** `build.py` → `advice()` oyuncu başına **en yeni 2 yorumu** siteye koyar (`[:2]`, ~715); `advice.json` 5 tutar,
arşiv (`takes/`) hepsini. Yani karttaki "Older" sadece haberlerden ve bu 2 yorumdan oluşur.

---

## 7. Serhat'ın istekleri (bu konuşmalardan)

- Maçtan sonra waiver kararını **maç notlarına bakarak** veriyor: hızlı taranmalı: sakatlık var mı, birinin dakikası mı arttı,
  takip ettiğimiz boştaki alma seviyesine geldi mi (4 Kas).
- **Her haber görünmeli** (deneme sürecinde önemli), ama tek bölüm: haberler tarih sırasıyla, bazılarının altında Claude yorumu,
  arada haberden bağımsız weekly review (5 Kas).
- Quick catch-up'ta **sadece Claude'un ürettiği** içerik (statik / şablon satır istemiyor); "Monster lines", "Your night" kaldırıldı.
- Etiket / eylem kelimesi yok; görüş Şimdi / ROS / Upside ve ihtimal.
- 5 Kas 21:11 ekran görüntüsündeki şikâyet (Reaves kartı): görüş her balonda tekrar, balon içinde balon, uzun paragraf box score'u
  tekrarlıyor, neyin değiştiği görünmüyor, NEW anlamı belirsiz, weekly review ile maç notu aynı ağırlıkta.

## 8. Tasarımcı sohbet için notlar

- Siteye dokunan her değişiklik `CLAUDE.md`'deki sırayla: önce `docs/tasarim.md`, dev dalı, `qa/run.py --before HEAD --scope …`, kural
  `tasarim.md`'ye. Bu brief'teki davranışlar (hangi yorum ne zaman gelir) `docs/claude_yorum.md` ve `collectors/events.py`'de; sunum için
  onları değiştirmeye gerek yok. Sunumun ihtiyaç duyduğu yeni alan olursa (ör. "görüş değişti mi" bayrağı, maç notunun kademesi `tier`)
  `advice.json` girdisine eklenebilir: o iş yorum tarafındaki sohbetle konuşulur.
- Şu an elde olup sitede kullanılmayan bilgiler: maç notunun kademesi (1 / 2 / 3, events.json'da; advice'a yazılmıyor), görüşün
  eski → yeni değişimi (`player_state.history` + takes arşivi), `now_why`, `changes`, izleme maddeleri ve ilerlemesi (`watch_rules`),
  Claude'un dönüş tarihi (`return`) ile ESPN'inki, oyuncu dosyası ve geçmiş.
- Örnek veri (5 Kas akşamı, v10): Austin Reaves → `player_state.json` / `advice.json` / `player_notes.json` içinde; Kel'el Ware, Daniel
  Gafford (ödünç rol), Paolo Banchero (uzun yokluk, Claude dönüşü ≠ ESPN), Kon Knueppel (maç içi sakatlık) iyi test oyuncuları.

## 9. Önceki öneri: Claude'un maketleri (5 Kas 21:20)

Serhat'ın beğenmediği ilk deneme; başlangıç noktası olarak, aynen kopyalanmak için değil. Statik HTML, telefon genişliği (390 px);
tarayıcıda açılır (yazı tipleri `site/fonts/`'tan). Kart sayıları ve görüşler 5 Kas v10 verisinden; bazı maç notu cümleleri
("Nothing changes: …") yeni biçimi göstermek için yazılmış örneklerdir. Görüntüler repoya konmadı (CLAUDE.md: repoda ekran görüntüsü yok);
HTML'i açmak ya da `qa/run.py`'nin Playwright'ıyla çekmek yeterli.

| Dosya | Fikir |
|---|---|
| [`tasarim_ornekleri/A_gorus_basta_akis_altta.html`](tasarim_ornekleri/A_gorus_basta_akis_altta.html) | Görüş bir kez, en üstte (Now / ROS / Upside kutuları, `now_why`, kısa gerekçe, izleme maddeleri ilerleme çubuğuyla, "Open player file"); altında akış: her olay bir satır (simge, başlık, tarih, box satırı, tek cümle CLAUDE hükmü); görüş değişince "Top 80 → Top 50" satırı; normal gece notsuz; "Show 6 earlier". |
| [`tasarim_ornekleri/B1_mac_notu_turleri.html`](tasarim_ornekleri/B1_mac_notu_turleri.html) | Maç notunun türlerine göre kart: normal gece ("= Top 80" çipi + tek cümle), görüşü değiştiren gece (vurgulu kart, VIEW UP, eski → yeni başlıkta), sebebi olan kötü gece (sebep önce, görüş aynı), blowout / dinlenme (soluk, tek satır), sakin seri tek satıra katlı; çip anahtarı. |
| [`tasarim_ornekleri/B2_haber_sakatlik_kartlari.html`](tasarim_ornekleri/B2_haber_sakatlik_kartlari.html) | Haber türlerine göre kart: maç içi sakatlık (kırmızı, ESPN ve Claude dönüş tarihi yan yana), uzun yokluk (zaman çizgisi: sakatlandı / bugün / ESPN / Claude, dönüş rampası), ödünç rol (Now / After / Upside), başlık + tek satır CLAUDE anlamı, izleme maddesi (maç maç ilerleme, sonuçlanınca yeşil / turuncu). |

Çizilmeyen üçüncü fikir: oyuncu kartında sekmeler (Now / Feed / File); File sekmesi `player_notes.json` + `player_history.json`'dan
(hikâye, sezonlar, sakatlıklar ve dönüş rampası, "X yokken" tablosu, izleme maddeleri, eski görüşlerimiz).
