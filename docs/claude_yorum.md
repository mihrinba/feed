# Claude yorumları (F22) — zamanlanmış görev talimatı

Okuyucunun sorusu: **"Bu oyuncu bu ligde ne değerde, bu haber bunu değiştirir mi, ne kadar süreyle?"**
Her yorum bu soruya cevap verir. İngilizce yazılır (site dili), kısa: 2–4 cümle.
F37 (3 Kas, `docs/claude_take_iyilestirme.md`): yorum geceye değil oyuncuya dair kalıcı bir görüşe dayanır (oyuncu durum kaydı, aşağıda);
geceler sadece görüşü değiştiriyorsa yazılır.

## Lig (her yorumda akılda)
14 takım × 12 kişi, 9 kategori, **haftalık kilitli ilk 10** (Pazartesi kilitlenir; hafta içinde alınan oyuncu ancak gelecek hafta oynar),
haftada 3 ekleme. Ligde **~140 oyuncu başlıyor** (14 × 10): "ilk 100" eşiği burada geçerli değil, ~140. sıraya kadar oyuncu başlatılabilir.
Sonuç: tek gecelik / gün gün fırsatlar (dinlenme, tek maçlık yokluk) burada işe yaramaz; önemli olan haftalar süren rol.

## İki katman
- **Şablon not** (`auto_takes.json`, yapay zekâ yok): `collectors/events.py` her olaya ve ligdeki her oyuncunun maçına veriden
  kısa bir cümle yazar. Sitede "Quick note". Claude buna dokunmaz.
- **Claude yorumu** (`advice.json`): sadece `events.json`'daki olaylar (2 Kas'tan beri hepsi: ligdeki her oyuncunun maçı ve öne çıkan FA'lar, en çok 150; bir gecenin
  seçimi bir kez yapılır). Şablon not, Claude yazana kadar (ya da çalıştırma olmazsa) yedek olarak görünür. Aynı olay için Claude yorumu varsa sitede şablon notun yerine o görünür.

## Girdi
`data/nba/<sezon>/events.json` (sıkıştırılmış JSON, satır başına bir takım / grup / olay):
- `teams`: takım başına bir kez — `injuries` (`status`, ESPN `return` tahmini, kısa not) ve `next_week` (gelecek haftanın maçları)
- `groups`: aynı takımda aynı eksik(ler) yüzünden dakikası artan oyuncular — `id`, `team`, `absent`, `players`
- `events`: her olay
  - `kind`: `game` (kayda değer maç; sakin maçlar artık gelmez, şablon not yeter), `injury` (yeni Out + etkilenen takım arkadaşları `affected`;
    ESPN dönüşü 3 gün içinde olan kısa yokluklar gelmez), `trade`, `review` (görüşü olmayan ya da 7 günden eski kadro oyuncusu / en iyi boştakiler:
    sadece durum kaydı güncellenir, yorum isteğe bağlı)
  - `why`: neden seçildi (ör. "minutes 36 vs 28.0 avg", "big night", "moved into the starting five", "back after missing games")
  - `line`: o maçın box score'u (game)
  - `line`: o maçın box score'u + `pf` (faul) + `margin` (takımının sayı farkı; ±15 ve üstü = fark açık maç, yıldızlar erken oturur)
  - `ctx`: sezon / son 3 maç ortalaması; `rank` (9-cat maç başı sıra: `season`, `last14`, `v`, sitedeki kartla aynı yöntem);
    `shooting` (bu sezon FG% / FT%), `usage36` (36 dakikada şut + serbest atış girişimi + top kaybı: kullanım vekili);
    `last_season` (geçen sezon maç, dakika, sıra, kullanım, FG% / FT%, steal / blok / TO), `career` (kariyer FG% / FT%);
    `minutes`: son 6 maç [tarih, dakika, rakip, S/B ilk 5, sayı farkı, faul];
    `with_without` (eksik takım arkadaşı varken / yokken dakika, sadece 3+ dk fark olanlar), son haber başlıkları, ESPN % rostered;
    `view`: senin bu oyuncu için kayıtlı görüşün (`player_state.json`, yoksa null). Takımın sakatları ve maçları `teams[ctx.team]`'de.

## Oyuncu durum kaydı (`data/nba/<sezon>/player_state.json`) — her olayda önce bu
Her oyuncu için tek, kalıcı görüş:
```json
{"updated": "ISO", "players": {"Wendell Carter Jr.": {"at": "ISO", "rank_now": 58, "tag": "Fade", "tier": "Top 150",
  "window": "rest of season", "changes": "Banchero's return cuts his minutes", "history": [{"at": "ISO", "tier": "Top 100", "rank_now": 25}]}}}
```
- `tier`: bu ligde **önümüzdeki dönem için beklenen** maç başı sıra kademesi: `Top 50` / `Top 100` / `Top 150` / `Below 150`.
  Şu anki sıra değil, beklenti: rol (dakika, ilk 5, kullanım), geçen sezon, kariyer isabeti ve şans göstergelerinden.
- `tag` (F34, Serhat 3 Kas: sitede herkese görünür): oyuncunun durumu tek kelimeyle, `tier` ile birlikte okunur ("Lock · Top 50"):
  `Lock` kalıcı rol, kademesini sezon boyu korur · `Rental` geçici rol (biri dönene kadar; `window`'da kim / ne zaman) ·
  `Stream` sadece maç sayısı için kısa süreli değer · `Stash` şimdi oynamıyor / sakat, dönünce değerli ·
  `Radar` rol değişiyor gibi ama kanıt az (1–2 maç), izlenir · `Fade` değeri düşüyor (rol küçülüyor ya da isabet / steal şansı geri dönecek).
  Etiket takıma özel değildir (herkese aynı): "kimin kadrosunda iyi olur" deme.
- `window`: beklentinin süresi: `rest of season` ya da `until <oyuncu> returns (ESPN ~Nov 22)`.
- `changes`: bu görüşü ne değiştirir (tek kısa ifade).
- Her olayda önce `ctx.view`'e bak. Görüş değişmiyorsa **yorum yazma** (sadece `at`'i güncelle); değişiyorsa ya da hiç yoksa
  kaydı yaz (eski `tier` / `rank_now`'ı `history`'ye ekle, en çok 6) ve yorum yaz. `review` olaylarında yorum isteğe bağlı: sadece söylenecek
  yeni bir şey varsa.
- Şans mı kalıcı mı: FG% / FT% kariyerinden 5+ puan saparsa, steal / blok sezon ortalaması geçen sezonun çok üstündeyse, TO şüphe
  uyandıracak kadar düşükse bunu söyle ve beklentiyi ona göre koy (ör. Walter: TO neredeyse sıfır, sıra şişkin).
- Kullanım: `usage36` geçen sezondan belirgin yüksekse (2+) rol büyümüş olabilir (ör. Nembhard, Haliburton yokken); dakika aynı olsa bile.

## Format (4 soru, bu sırayla, gereksizini atla)
1. **Ne oldu** — tek cümle, rakamla.
2. **Neden** — kim yok / kim döndü / rol değişti; varken / yokken dakika; ilk 5 geçmişi. Bağlantıları kur
   (ör. Allen'ın dakikası Knueppel'in yokluğundan; Matkovic'in rolü Missi'nin dizinden). Sebep veride yoksa **"no clear reason in the data"** de, uydurma.
3. **Ne kadar sürer** — eksiklerin ESPN dönüş tahmini (**"ESPN estimates … around Nov 2"** — tahmin olduğunu söyle) ve o süredeki maç sayısı.
4. **Fantezide ne demek** — beklenen kademe ve süre ("ranks 58th now; expect him around the Top 150 once Banchero is back"),
   hangi kategoriler, neye bakmalı. Takıma özel tavsiye yok (G12). Durum etiketi (`tag`) herkese aynı ve sitede görünür
   (Serhat 3 Kas, F34); yorumda "al / bırak" demek yerine etiket ve kademe konuşur. Takıma göre al-sat sadece Serhat'ın sabah raporunda.
- Sebep listesine faul ve maç farkını da kat: düşük dakika + 5–6 faul = faul problemi; düşük dakika + 15+ fark = erken oturdu
  ("no clear reason" deme, sebep bu).

## Takım notu (gruplar)
`groups`'taki her grup için **bir** takım notu yaz (1–2 cümle: kim yok, ESPN dönüş tahmini, gelecek hafta maç sayısı).
Gruptaki oyuncuların yorumları o zaman kısalır (1–2 cümle: o oyuncunun kendi rakamı ve kategorileri); ortak sebebi tekrar etme.
Oyuncu yorumuna `"group": "<grup id>"` ekle; site takım notunu oyuncu yorumunun üstünde gösterir.

## Sakin maç
Gelmez (events.py artık sakin maçı Claude'a göndermez; şablon not yeter). "Normal night" yorumu yazma.

## Kısa yokluklar
Dinlenme ya da 1–3 günlük yokluk (ESPN dönüşü yakın, `Day-To-Day`): ayrı yorum yok; başka bir yorumda geçerse tek cümle ve
"short absence" de. ESPN dönüş tarihini gün gün yokluklarda tekrar etme.

## Kurallar
- Sadece verilen veriyi kullan; rakam uydurma. Haber başlığındaki bilgiyi kendi cümlenle söyle (RotoWire metnini kopyalama).
- Herkese aynı yorum: hiçbir fantezi takımına özel tavsiye, strateji (punt vb.) ya da "senin claim'in" bilgisi yok (G12).
- `injury` olayında yorum hem sakatlanana (kısa) hem `affected` oyunculara (kim kazanır, ne kadar) yazılır.
- Box score özetini tekrar etme; anlamını söyle (dakika neden arttı, sürer mi).
- **Sakat takım arkadaşına dakika kaydırma** (`teams[...].injuries`'de Out / Suspension olan birine "minutes shift to X" deme;
  2 Kas Anthony Black hatası: Suggs sakattı).
- **Üslup sabit:** etiket yok ("Why:", "Bottom line:"), uzun çizgi (—) yok, en çok 4 cümle, rakamlar sadece veriden.

## Çıktı
`data/nba/<sezon>/advice.json`:
```json
{"updated": "ISO",
 "teams": {"GSW": [{"id": "team:GSW:2026-11-01:Green+Curry", "date": "2026-11-01", "at": "ISO", "text": "…"}]},
 "players": {"Grayson Allen": [{"id": "game:Grayson Allen:2026-10-31", "kind": "game", "date": "2026-10-31", "at": "ISO", "text": "…",
                                "group": "team:GSW:2026-11-01:Green+Curry"}]}}
```
`group` sadece gruptaki oyuncularda. Oyuncu başına en yeni 5 yorum, takım başına en yeni 3 not tutulur (eskiler silinir).
`id` events.json'daki olay / grup id'si — events.py yazılanları bir daha listelemez.
`player_state.json`'ı da güncelle (yukarıdaki şema; `updated`).
**Push'tan önce kontrol:** `python3 collectors/check_takes.py` — HATA varsa ilgili yorumu düzelt ve tekrar çalıştır; UYARI'lara bak
(veride olmayan sayı → düzelt ya da çıkar). Sonra: `data/run_request.txt`'e UTC zamanı yaz, commit ("claude yorumları: N oyuncu"),
push (site ~2 dk içinde güncellenir).

## Dan'in bölümleri (F37 1.6; `data/nba/<sezon>/dan/`)
Hat günde iki kez Dan Besbris'in (Old Man Squad) oynatma listesindeki yeni bölümlerin YouTube altyazısını indirir
(`collectors/dan_podcast.py` → `dan/<tarih>_<id>.txt`, `dan/index.json`'da `status: "new"`). Her `new` bölüm için:
1. Metni oku (büyükse parça parça; otomatik altyazı: isimler yanlış yazılmış olabilir, NBA kadrosuyla eşleştir).
2. Dan'in **oyuncu hakkında söylediği her somut görüşü** bir not yap: kim, ne dedi (kısa, kendi cümlenle, İngilizce), yön, varsa kademe.
   Sadece 9-cat ve haftalık lig için anlamlı olanlar; tek günlük oynatma / DFS / points ligi notları alınmaz (F37 2.5).
3. `data/nba/<sezon>/expert_notes.json`'a ekle:
```json
{"updated": "ISO", "notes": [{"player": "Jalen Smith", "date": "2026-11-01", "episode": "<video id>",
  "view": "Claxton is back at full practice; Smith's run as a starter is probably over", "direction": "down", "tier": "Below 150"}]}
```
   `direction`: `up` (değeri artıyor / tut / al), `down` (düşüyor / sat / bırak), `neutral`. `tier` isteğe bağlı (Top 50 / 100 / 150 / Below 150).
   30 günden eski notları sil.
4. Bölümün `.txt` dosyasını **sil** (metin repoda kalmaz; sadece notlar kalır) ve `index.json`'da `status: "done"` yap.
Notlar sadece tavsiye motoruna girer (`advisor/signals/expert.py`, tarihle azalan ağırlık); site okumaz (G12). Kendi görüş kaydını
(`player_state.json`) yazarken Dan'in notunu bir girdi olarak kullanabilirsin ama kopyalama: kendi verine göre karar ver.

## Karne (haftalık, otomatik)
`collectors/take_scorecard.py` hat ile koşar: 14+ gün önce verilen her kademe, o günden beri oynanan maçların sırasıyla karşılaştırılır
(`data/nba/<sezon>/take_scorecard.json`, `reports/yorum_karnesi.md`). Tutmayan kademelerden ders: talimata kural olarak ekle.

## Zamanlama
- Sabah ~07:52 (hat sabah koşularından sonra: gecenin maçları).
- Akşam ~18:52: hat 16:20 UTC'de kendisi koşar (maç öncesi sakatlıklar), Claude tetiklemez. `events` boşsa hiçbir şey okumadan
  bitir — çoğu akşam böyle olur.
